import re
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from rest_framework.permissions import SAFE_METHODS, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from accounts.api import MemberView, refuse, text
from portfolio.models import Post

from .models import Comment

# If the network drops and the same comment is sent again, the second one isn't saved.
SAME_WITHIN = timedelta(minutes=10)
PAGE_SIZE = 20
MODERATE = "comments.change_comment"


def clean(request):
    """The comment text and an error code. Text made only of invisible characters counts as empty."""
    value = re.sub(r"\n{3,}", "\n\n", text(request, "text").replace("\r\n", "\n")).strip()
    if not any(char.isprintable() and not char.isspace() for char in value):
        return "", "blank"
    return value, "max_length" if len(value) > Comment.LIMIT else None


def commentable():
    return Post.objects.visible().filter(kind__in=Post.WITH_COMMENTS)


def author(user):
    member = user.member
    return {
        # null for a hidden profile that has no name yet.
        "name": member.shown_name,
        "avatar": reverse("media", args=[member.avatar.name]) if member.avatar else None,
        # A hidden profile's address and login aren't revealed here either.
        "username": user.username if member.public else None,
        "owner": user.is_superuser,
    }


def moderator(user):
    return user.is_staff and user.has_perm(MODERATE)


def row(comment, user):
    shown = comment.shown
    mine = shown and comment.user_id == user.pk
    return {
        "id": comment.pk,
        "author": author(comment.user) if shown else None,
        "text": comment.text if shown else None,
        "created_at": comment.created_at,
        "edited": bool(comment.edited_at),
        "mine": mine,
        "can_hide": shown and not mine and moderator(user),
    }


class CommentsView(MemberView):
    """The comments of one article or community topic: newest first, replies in the order they were written."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    throttle_scope = "comments"

    def get_throttles(self):
        return [] if self.request.method in SAFE_METHODS else super().get_throttles()

    def page(self, request, threads):
        """?page=2 or ?with=15: the page that holds comment 15."""
        pages = Paginator(threads.order_by("-pk"), PAGE_SIZE)
        wanted = request.query_params.get("with", "")
        found = Comment.objects.filter(pk=wanted).first() if wanted.isdecimal() else None
        if found:
            newer = threads.filter(pk__gt=found.parent_id or found.pk).count()
            return pages.get_page(newer // PAGE_SIZE + 1)
        return pages.get_page(request.query_params.get("page"))

    def get(self, request, slug):
        post = get_object_or_404(commentable(), slug=slug)
        comments = post.comments.select_related("user__member")
        page = self.page(request, comments.threads())
        roots = list(page.object_list)
        replies = {root.pk: [] for root in roots}
        for reply in comments.shown().filter(parent__in=roots).order_by("pk"):
            replies[reply.parent_id].append(row(reply, request.user))
        return Response(
            {
                "open": post.comments_open,
                "count": post.comments.shown().count(),
                "threads": [{**row(root, request.user), "replies": replies[root.pk]} for root in roots],
                "page": page.number,
                "pages": page.paginator.num_pages,
            }
        )

    def post(self, request, slug):
        post = get_object_or_404(commentable(), slug=slug)
        if not post.comments_open:
            return refuse(form="closed")
        value, wrong = clean(request)
        if wrong:
            return refuse(text=wrong)
        with transaction.atomic():
            # Two simultaneous requests from one person are handled one after the other.
            User.objects.select_for_update().filter(pk=request.user.pk).first()
            parent = None
            if number := text(request, "parent"):
                parent = Comment.lock(pk=number, post=post, parent=None) if number.isdecimal() else None
                if not parent or not parent.shown:
                    return refuse(form="gone")
                if parent.replies.shown().count() >= Comment.REPLIES:
                    return refuse(form="full")
            same = {"post": post, "user": request.user, "parent": parent, "text": value}
            if not Comment.objects.filter(**same, created_at__gt=timezone.now() - SAME_WITHIN).exists():
                # An admin's own words aren't news to them.
                Comment.objects.create(**same, reviewed=moderator(request.user))
        return Response(status=201)


class CommentView(MemberView):
    """Edit and delete your own comment. An admin hides other people's comments from here."""

    throttle_scope = "comments"

    def find(self, request, pk):
        comment = get_object_or_404(Comment.objects.select_related("user__member"), pk=pk)
        if not comment.shown:
            raise Http404
        return comment, comment.user_id == request.user.pk

    def patch(self, request, pk):
        comment, mine = self.find(request, pk)
        if not mine:
            raise Http404
        value, wrong = clean(request)
        if wrong:
            return refuse(text=wrong)
        if value != comment.text:
            # A comment deleted or hidden in the meantime doesn't come back through an edit.
            alive = Comment.objects.filter(pk=pk, user=request.user, hidden=False)
            alive.update(text=value, edited_at=timezone.now(), reviewed=moderator(request.user))
        return Response(status=204)

    def delete(self, request, pk):
        comment, mine = self.find(request, pk)
        if mine:
            comment.remove()
        elif moderator(request.user):
            Comment.objects.filter(pk=pk).update(hidden=True, reviewed=True)
        else:
            raise Http404
        return Response(status=204)
