from django.contrib.auth import get_user_model
from questions.models import Tag
from django.db.models.aggregates import Count
from .models import Profile

User = get_user_model()

def sidebar_data(_):
    return {
        "popular_tags": get_tags(),
        "top_users": [p.name for p in get_top_users()],
    }

def get_tags():
    return Tag.objects.get_queryset().annotate(question_count=Count("question")).order_by("-question_count", "pk")[:20]

def get_top_users():
    return Profile.objects.get_queryset().annotate(answer_count=Count("answer")).order_by("-answer_count", "pk")[:10]