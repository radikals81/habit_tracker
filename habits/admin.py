from django.contrib import admin

from .models import ActivityFeedItem, Friendship, Habit, HabitLog


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "frequency", "is_active", "start_date", "created_at")
    list_filter = ("is_active", "frequency")
    search_fields = ("name", "user__username")


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ("habit", "date", "status", "created_at")
    list_filter = ("status", "date")
    search_fields = ("habit__name", "habit__user__username")


@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    list_display = ("from_user", "to_user", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("from_user__username", "to_user__username")


@admin.register(ActivityFeedItem)
class ActivityFeedItemAdmin(admin.ModelAdmin):
    list_display = ("actor", "verb", "habit", "created_at")
    list_filter = ("verb",)
    search_fields = ("actor__username", "habit__name")
