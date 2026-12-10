from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from django.db import transaction

from .models import *
from .forms import *

# Create your views here.

def login_view(request):
    next_url = request.POST.get("next") or request.GET.get("next")
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"]
            )
            if user is not None:
                next_url = validate_next(request, next_url)
                login(request, user)
                return redirect(next_url)
            form.add_error(
                None,
                "Вы ввели неправильный логин или пароль."
            )
    else:
        form = LoginForm()
    return render(request, "core/login.html", {"form": form, "next": next_url})

def logout_view(request):
    if request.method == "POST":
        next_url = request.POST.get("next")
        logout(request)
        next_url = validate_next(request, next_url)
    return redirect(next_url)

def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST, request.FILES)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
            login(request, user)
            return redirect("index")
    else:
        form = SignupForm()
    return render(request, "core/signup.html", {"form": form})

@login_required
def profile_view(request):
    profile = get_object_or_404(Profile, user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                form.save()
                if form.cleaned_data.get("new_password"):
                    update_session_auth_hash(request, request.user)
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile, user=request.user)
    return render(request, "core/profile.html", {"form": form, "profile": profile})

def validate_next(request, next_url):
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
            pass
    else:
        next_url = "index"
    return next_url
