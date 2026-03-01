from django.conf import settings
from django.db import models


class Habit(models.Model):
    DAILY = "daily"
    WEEKLY = "weekly"
    WEEKDAYS = "weekdays"

    FREQUENCY_CHOICES = [
        (DAILY, "매일"),
        (WEEKDAYS, "주중(월~금)"),
        (WEEKLY, "주x회"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    frequency = models.CharField(
        max_length=20,
        choices=FREQUENCY_CHOICES,
        default=DAILY,
    )
    start_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.user.username})"


class HabitLog(models.Model):
    STATUS_DONE = "done"
    STATUS_MISSED = "missed"

    STATUS_CHOICES = [
        (STATUS_DONE, "완료"),
        (STATUS_MISSED, "실패"),
    ]

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name="logs",
    )
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_DONE,
    )
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("habit", "date")
        ordering = ["-date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.habit.name} - {self.date} - {self.get_status_display()}"


class Friendship(models.Model):
    STATUS_PENDING = "pending"
    STATUS_ACCEPTED = "accepted"

    STATUS_CHOICES = [
        (STATUS_PENDING, "대기중"),
        (STATUS_ACCEPTED, "수락됨"),
    ]

    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="friendships_sent",
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="friendships_received",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_user", "to_user")

    def __str__(self) -> str:
        return f"{self.from_user} -> {self.to_user} ({self.status})"


class ActivityFeedItem(models.Model):
    VERB_CHECKED_IN = "checked_in"
    VERB_CREATED_HABIT = "created_habit"

    VERB_CHOICES = [
        (VERB_CHECKED_IN, "체크인"),
        (VERB_CREATED_HABIT, "새 습관 생성"),
    ]

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activity_items",
    )
    verb = models.CharField(max_length=50, choices=VERB_CHOICES)
    habit = models.ForeignKey(Habit, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.actor} {self.get_verb_display()} ({self.created_at:%Y-%m-%d})"

