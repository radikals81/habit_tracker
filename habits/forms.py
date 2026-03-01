from django import forms
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Habit, HabitLog


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ["name", "description", "frequency", "start_date", "is_active"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
        }


class HabitLogForm(forms.ModelForm):
    class Meta:
        model = HabitLog
        fields = ["status", "note"]


class FriendSearchForm(forms.Form):
    query = forms.CharField(label="사용자 검색", max_length=150)

    def search(self, *, current_user):
        User = get_user_model()
        q = self.cleaned_data.get("query", "").strip()
        if not q:
            return User.objects.none()
        return (
            User.objects.filter(
                Q(username__icontains=q) | Q(email__icontains=q),
            )
            .exclude(id=current_user.id)
            .order_by("username")
        )

