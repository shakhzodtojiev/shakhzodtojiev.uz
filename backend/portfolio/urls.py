from django.urls import path

from .views import HealthView, MessageCreateView, PostListView, PostView, SiteView

urlpatterns = [
    path("site/", SiteView.as_view()),
    path("posts/", PostListView.as_view()),
    path("posts/<slug:slug>/", PostView.as_view()),
    path("messages/", MessageCreateView.as_view()),
    path("health/", HealthView.as_view()),
]
