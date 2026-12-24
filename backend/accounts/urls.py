from django.urls import path

from . import views

urlpatterns = [
    path("options/", views.OptionsView.as_view()),
    path("signup/", views.SignupView.as_view()),
    path("login/", views.LoginView.as_view()),
    path("logout/", views.LogoutView.as_view()),
    path("forgot/", views.ForgotView.as_view()),
    path("reset/", views.ResetView.as_view()),
    path("code/", views.CodeView.as_view()),
    path("code/confirm/", views.ConfirmView.as_view()),
    path("providers/<str:name>/start/", views.ProviderStartView.as_view()),
    path("providers/<str:name>/finish/", views.ProviderFinishView.as_view()),
    path("me/", views.MeView.as_view()),
    path("me/avatar/", views.AvatarView.as_view()),
    path("me/account/", views.AccountView.as_view()),
    path("me/password/", views.PasswordView.as_view()),
    path("me/connect/<str:name>/", views.ConnectView.as_view()),
    path("me/code/", views.MyCodeView.as_view()),
    path("me/code/confirm/", views.MyConfirmView.as_view()),
    path("me/remove/", views.RemoveView.as_view()),
    path("me/sessions/", views.SessionsView.as_view()),
    path("me/sessions/<int:pk>/", views.SessionView.as_view()),
    path("members/<str:username>/", views.CardView.as_view()),
]
