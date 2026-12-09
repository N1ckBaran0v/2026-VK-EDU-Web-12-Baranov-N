from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http.response import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_POST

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
    page_obj = paginate(Question.objects.get_new(get_profile(request)), request)
    return render(request, "questions/index.html", {"page_obj": page_obj})

def hot_view(request):
    page_obj = paginate(Question.objects.get_hot(get_profile(request)), request)
    return render(request, "questions/hot.html", {"page_obj": page_obj})

def tag_view(request, tag_slug):
    tag = get_object_or_404(Tag, slug=tag_slug)
    page_obj = paginate(Question.objects.get_by_tag(tag_slug, get_profile(request)), request)
    return render(request, "questions/tag.html", {"tag": tag, "page_obj": page_obj})

def question_view(request, question_id):
    profile = get_profile(request)
    question = get_object_or_404(Question.objects.get_for_user(profile), pk=question_id)    
    answers = Answer.objects.get_by_question(question, profile)
    page_obj = paginate(answers, request)
    if request.method == "POST":
        if not request.user.is_authenticated:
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
    context = {"question": question, "page_obj": page_obj, "answer_form": form, "can_mark_correct": question.profile == profile}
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

def get_profile(request):
    profile = None
    if request.user.is_authenticated:
        profile = request.user.profile
    return profile

@login_required
@require_POST
def question_vote_view(request):
    profile = get_profile(request)
    form = QuestionVoteForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    vote = form.save(profile)
    rating = get_object_or_404(Question.objects.get_for_user(profile), pk=form.cleaned_data["question_id"]).rating
    return JsonResponse({"rating": rating, "user_vote": vote.value if vote else None})

@login_required
@require_POST
def answer_vote_view(request):
    profile = get_profile(request)
    form = AnswerVoteForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    vote = form.save(profile)
    rating = get_object_or_404(Answer.objects.get_for_user(profile), pk=form.cleaned_data["answer_id"]).rating
    return JsonResponse({"rating": rating, "user_vote": vote.value if vote else None})

@require_POST
@login_required
def mark_correct_view(request):
    question_id = request.POST.get("question_id")
    answer_id = request.POST.get("answer_id")
    if not question_id or not answer_id:
        return JsonResponse({"error": "Не указаны ID вопроса или ответа"}, status=400)
    profile = get_profile(request)
    question = get_object_or_404(Question.objects.get_for_user(profile), pk=question_id)
    if question.profile_id != profile.pk:
        return JsonResponse({"error": "Только автор вопроса может выбирать правильные ответы"}, status=403)
    answer = get_object_or_404(Answer.objects.get_for_user(profile), pk=answer_id)
    answer.is_correct = not answer.is_correct
    answer.save(update_fields=["is_correct"])
    return JsonResponse({"is_correct": answer.is_correct, "answer_id": answer.pk})