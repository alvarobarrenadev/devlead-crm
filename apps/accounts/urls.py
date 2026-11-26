from django.urls import path

from . import team_views, views

app_name = "accounts"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("profile/password/", views.password_change, name="password_change"),
]

urlpatterns += [
    path("team/", team_views.team_list, name="team_list"),
    path("team/new/", team_views.team_create, name="team_create"),
    path("team/<int:pk>/edit/", team_views.team_edit, name="team_edit"),
    path(
        "team/<int:pk>/reset-password/",
        team_views.team_reset_password,
        name="team_reset_password",
    ),
    path("team/<int:pk>/assign/", team_views.team_assign, name="team_assign"),
    path("team/<int:pk>/activate/", team_views.team_activate, name="team_activate"),
    path("team/<int:pk>/deactivate/", team_views.team_deactivate, name="team_deactivate"),
]
