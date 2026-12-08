from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse

from .models import *
from .forms import *

# Create your views here.

PAGE_SIZE = 20

def paginate(objects_list, request, per_page=PAGE_SIZE):
    page_num = request.GET.get("page", 1)
    paginator = Paginator(objects_list, per_page)
    try:
        page = paginator.page(page_num)
    except PageNotAnInteger:
        page = paginator.page(1)
    except EmptyPage:
        page = paginator.page(paginator.num_pages if int(page_num) > paginator.num_pages else 1)
    return page

def index_view(request):
    data = get_data(is_authentificated=False)
    data["page_obj"] = paginate(Question.objects.get_new(), request)
    return render(request, "questions/index.html", data)

def hot_view(request):
    data = get_data(is_authentificated=False)
    data["page_obj"] = paginate(Question.objects.get_hot(), request)
    return render(request, "questions/hot.html", data)

def tag_view(request, tag_slug):
    data = get_data(is_authentificated=False)
    data["tag"] = get_object_or_404(Tag, slug=tag_slug)
    data["page_obj"] = paginate(Question.objects.get_by_tag(tag_slug), request)
    return render(request, "questions/tag.html", data)

def question_view(request, question_id):
    question = get_object_or_404(Question, pk=question_id)    
    answers = Answer.objects.get_by_question(question)
    page_obj = paginate(answers, request)
    if request.method == "POST":
        if not request.user.is_authentificated:
            return redirect("login")
        form = AnswerForm(request.POST, question=question, profile=request.user.profile)
        if form.is_valid():
            answer = form.save()
            answer_ids = list(answers.values_list("pk", flat=True))
            answer_position = answer_ids.index(answer.pk)
            page_number = answer_position // PAGE_SIZE + 1
            url = reverse("question", kwargs={"question_id": question.pk})
            return redirect(f"{url}?page={page_number}#answer-{answer.pk}")
    else:
        form = AnswerForm(question=question, profile=request.user.profile)
    context = {"question": question, "page_obj": page_obj, "answer_form": form, "can_mark_correct": False}
    return render(request, "questions/question.html", context)

@login_required
def ask_view(request):
    if request.method == "POST":
        form = QuestionForm(request.POST, profile=request.user.profile)
        if form.is_valid():
            question = form.save()
            return redirect("question", question_id=question.pk)
    else:
        form = QuestionForm(profile=request.user.profile)
    context = {"form": form}
    return render(request, "questions/ask.html", context)

# Заглушки

def get_data(is_authentificated=False):
    data = {
        "popular_tags": get_tags(),
        "top_users": get_top_users(),
    }
    if is_authentificated:
        data["user"] = {
            "is_authenticated": True,
            "username": "Red Guy",
            "avatar_url": "core/img/avatar.png",
        }
    else:
        data["user"] = {
            "is_authenticated": False,
        }
    return data

def get_tags():
    return [
        "frontend",
        "backend",
        "devops",
        "security",
        "testing",
        "docker",
        "kubernetes",
        "postgresql",
        "mongodb",
        "redis",
        "graphql",
        "rest-api",
        "microservices",
        "machine-learning",
        "algorithms",
        "git",
        "linux",
        "nginx",
        "ci-cd",
        "cloud",
    ]


def get_top_users():
    return [
        "Uncle Sam",
        "Red Guy",
        "Count Dooku",
        "S. Holmes",
        "Darth Vader",
        "Lara Croft",
        "Gordon Freeman",
        "Princess Leia",
        "W. White",
        "Tyler Durden",
    ]