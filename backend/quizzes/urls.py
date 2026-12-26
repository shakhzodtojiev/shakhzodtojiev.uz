from django.urls import path

from .views import MemberScoresView, MyScoresView, QuizCheckView, QuizListView, QuizView, RankingView

urlpatterns = [
    path("quizzes/", QuizListView.as_view()),
    path("quizzes/<slug:slug>/", QuizView.as_view()),
    path("quizzes/<slug:slug>/check/", QuizCheckView.as_view()),
    path("ranking/", RankingView.as_view()),
    path("me/scores/", MyScoresView.as_view()),
    path("members/<str:username>/scores/", MemberScoresView.as_view()),
]
