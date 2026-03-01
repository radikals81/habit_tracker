from datetime import timedelta

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import FriendSearchForm, HabitForm, HabitLogForm
from .models import ActivityFeedItem, Friendship, Habit, HabitLog


@login_required
def dashboard(request):
    today = timezone.localdate()
    habits = Habit.objects.filter(user=request.user, is_active=True).prefetch_related("logs")

    stats = []
    for habit in habits:
        logs = list(habit.logs.order_by("-date"))
        total = len(logs)
        done = sum(1 for log in logs if log.status == HabitLog.STATUS_DONE)

        # 간단한 현재 스트릭 계산
        streak = 0
        current_date = today
        log_by_date = {log.date: log for log in logs}
        while True:
            log = log_by_date.get(current_date)
            if log and log.status == HabitLog.STATUS_DONE:
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break

        stats.append(
            {
                "habit": habit,
                "total_logs": total,
                "done_logs": done,
                "success_rate": int(done / total * 100) if total else None,
                "current_streak": streak,
            }
        )

    today_logs = HabitLog.objects.filter(habit__user=request.user, date=today).select_related("habit")
    done_habit_ids = {log.habit_id for log in today_logs if log.status == HabitLog.STATUS_DONE}

    return render(
        request,
        "habits/dashboard.html",
        {
            "today": today,
            "stats": stats,
            "done_habit_ids": done_habit_ids,
        },
    )


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("habits:dashboard")
    else:
        form = UserCreationForm()

    return render(request, "habits/signup.html", {"form": form})


@login_required
def habit_list(request):
    habits = Habit.objects.filter(user=request.user).order_by("-is_active", "name")
    return render(request, "habits/habit_list.html", {"habits": habits})


@login_required
def habit_create(request):
    if request.method == "POST":
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            ActivityFeedItem.objects.create(
                actor=request.user,
                verb=ActivityFeedItem.VERB_CREATED_HABIT,
                habit=habit,
            )
            return redirect("habits:habit_list")
    else:
        form = HabitForm()

    return render(request, "habits/habit_form.html", {"form": form})


@login_required
def habit_update(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == "POST":
        form = HabitForm(request.POST, instance=habit)
        if form.is_valid():
            form.save()
            return redirect("habits:habit_list")
    else:
        form = HabitForm(instance=habit)

    return render(request, "habits/habit_form.html", {"form": form, "habit": habit})


@login_required
def habit_delete(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == "POST":
        habit.delete()
        return redirect("habits:habit_list")
    return render(request, "habits/habit_confirm_delete.html", {"habit": habit})


@login_required
def today_checkins(request):
    today = timezone.localdate()
    habits = Habit.objects.filter(user=request.user, is_active=True).order_by("name")

    logs_by_habit = {
        log.habit_id: log
        for log in HabitLog.objects.filter(habit__in=habits, date=today).select_related("habit")
    }

    if request.method == "POST":
        habit_id = request.POST.get("habit_id")
        habit = get_object_or_404(Habit, id=habit_id, user=request.user)
        log, _ = HabitLog.objects.get_or_create(habit=habit, date=today)
        form = HabitLogForm(request.POST, instance=log)
        if form.is_valid():
            form.save()
            if log.status == HabitLog.STATUS_DONE:
                ActivityFeedItem.objects.create(
                    actor=request.user,
                    verb=ActivityFeedItem.VERB_CHECKED_IN,
                    habit=habit,
                )
            return redirect("habits:today_checkins")
    else:
        form = HabitLogForm()

    habit_items = [
        {"habit": habit, "log": logs_by_habit.get(habit.id)}
        for habit in habits
    ]

    return render(
        request,
        "habits/today_checkins.html",
        {
            "today": today,
            "habit_items": habit_items,
            "form": form,
        },
    )


@login_required
def friends(request):
    friendships = Friendship.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status=Friendship.STATUS_ACCEPTED,
    ).select_related("from_user", "to_user")

    incoming_requests = Friendship.objects.filter(
        to_user=request.user,
        status=Friendship.STATUS_PENDING,
    ).select_related("from_user")

    outgoing_requests = Friendship.objects.filter(
        from_user=request.user,
        status=Friendship.STATUS_PENDING,
    ).select_related("to_user")

    if request.method == "POST":
        form = FriendSearchForm(request.POST)
        results = None
        if form.is_valid():
            results = form.search(current_user=request.user)
    else:
        form = FriendSearchForm()
        results = None

    return render(
        request,
        "habits/friends.html",
        {
            "friendships": friendships,
            "incoming_requests": incoming_requests,
            "outgoing_requests": outgoing_requests,
            "form": form,
            "results": results,
        },
    )


@login_required
def send_friend_request(request, user_id):
    to_user = get_object_or_404(Friendship._meta.get_field("to_user").remote_field.model, id=user_id)
    if to_user != request.user:
        Friendship.objects.get_or_create(
            from_user=request.user,
            to_user=to_user,
            defaults={"status": Friendship.STATUS_PENDING},
        )
    return redirect("habits:friends")


@login_required
def respond_friend_request(request, friendship_id, action):
    friendship = get_object_or_404(Friendship, id=friendship_id, to_user=request.user)
    if action == "accept":
        friendship.status = Friendship.STATUS_ACCEPTED
        friendship.save()
    elif action == "reject":
        friendship.delete()
    return redirect("habits:friends")


@login_required
def feed(request):
    friend_ids = {request.user.id}
    accepted = Friendship.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status=Friendship.STATUS_ACCEPTED,
    ).select_related("from_user", "to_user")
    for fr in accepted:
        friend_ids.add(fr.from_user_id)
        friend_ids.add(fr.to_user_id)

    items = (
        ActivityFeedItem.objects.filter(actor_id__in=friend_ids)
        .select_related("actor", "habit")
        .order_by("-created_at")[:50]
    )

    return render(
        request,
        "habits/feed.html",
        {
            "items": items,
        },
    )
