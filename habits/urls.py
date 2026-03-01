from django.urls import path
from . import views

app_name = "habits"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("signup/", views.signup, name="signup"),
    path("habits/", views.habit_list, name="habit_list"),
    path("habits/new/", views.habit_create, name="habit_create"),
    path("habits/<int:pk>/edit/", views.habit_update, name="habit_update"),
    path("habits/<int:pk>/delete/", views.habit_delete, name="habit_delete"),
    path("today/", views.today_checkins, name="today_checkins"),
    path("friends/", views.friends, name="friends"),
    path("friends/send/<int:user_id>/", views.send_friend_request, name="send_friend_request"),
    path(
        "friends/respond/<int:friendship_id>/<str:action>/",
        views.respond_friend_request,
        name="respond_friend_request",
    ),
    path("feed/", views.feed, name="feed"),
]

