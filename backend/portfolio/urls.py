from django.urls import path

from .views import HealthView, MessageCreateView, SiteView

urlpatterns = [
    path("site/", SiteView.as_view()),
    path("messages/", MessageCreateView.as_view()),
    path("health/", HealthView.as_view()),
]
