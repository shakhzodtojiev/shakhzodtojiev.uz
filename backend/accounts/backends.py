from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Count, Q


def find_user(login):
    """The account for a login or an email.

    Several accounts can carry the same email. Admins come first, then whoever confirmed it, then the oldest
    account: a stranger can't block someone's sign-in by opening an account with their email.
    """
    login = login.strip()
    # The database treats "ı" and "i" as equal, the attempt counter doesn't. So only ASCII gets through.
    if not login or not login.isascii():
        return None
    if user := User.objects.filter(username__iexact=login).first():
        return user
    if "@" not in login:
        return None
    confirmed = Q(identities__provider="email", identities__subject=login.lower())
    users = User.objects.filter(email__iexact=login).annotate(confirmed=Count("identities", filter=confirmed))
    return users.order_by("-is_staff", "-confirmed", "date_joined").first()


class LoginOrEmailBackend(ModelBackend):
    """Both the site and the admin panel accept a login or an email."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        user = find_user(username)
        if user is None:
            # The password is hashed anyway, so the response time doesn't reveal that the account is missing.
            User().set_password(password)
            return None
        return user if user.check_password(password) and self.user_can_authenticate(user) else None
