from django.urls import path

from .views import QuizCheckView, QuizListView, QuizView

urlpatterns = [
    path("quizzes/", QuizListView.as_view()),
    path("quizzes/<slug:slug>/", QuizView.as_view()),
    path("quizzes/<slug:slug>/check/", QuizCheckView.as_view()),
]
