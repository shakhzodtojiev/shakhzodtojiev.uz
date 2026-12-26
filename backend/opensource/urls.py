from django.urls import path

from .views import ProgramListView, ProgramView

urlpatterns = [
    path("programs/", ProgramListView.as_view()),
    path("programs/<slug:slug>/", ProgramView.as_view()),
]
