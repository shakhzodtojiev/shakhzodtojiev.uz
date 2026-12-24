from django.urls import path

from .views import CommentsView, CommentView

urlpatterns = [
    path("posts/<slug:slug>/comments/", CommentsView.as_view()),
    path("comments/<int:pk>/", CommentView.as_view()),
]
