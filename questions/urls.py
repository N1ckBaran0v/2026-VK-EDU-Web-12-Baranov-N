from django.urls import path
from . import views

urlpatterns = [
    path("", views.index_view, name="index"),
    path("hot/", views.hot_view, name="hot"),
    path("tag/<str:tag_slug>", views.tag_view, name="tag"),
    path("question/<int:question_id>/", views.question_view, name="question"),
    path("ask/", views.ask_view, name="ask"),
    path("question/vote/", views.question_vote_view, name="question_vote"),
    path("answer/vote/", views.answer_vote_view, name="answer_vote"),
    path("answer/mark_correct/", views.mark_correct_view, name="mark_correct"),
]