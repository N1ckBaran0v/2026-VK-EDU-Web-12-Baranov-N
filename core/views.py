from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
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
    return render(request, "core/login.html", {
        "form": form,
        "next": next_url,
    })

def logout_view(request):
    if request.method == "POST":
        next_url = request.POST.get("next")
        logout(request)
        next_url = validate_next(request, next_url)
    return redirect(next_url)

def signup_view(request):
    data = get_data()
    data["errors"] = {
        "login": ["Некорректный логин"],
        "username": ["Некорректное имя пользователя"],
        "email": ["Некорректная почта"],
        "password": ["Пароли не совпадают"]
    }
    return render(request, "core/signup.html", data)

def profile_view(request):
    data = get_data(is_authentificated=True)
    data["errors"] = {
        "login": ["Некорректный логин"],
        "username": ["Некорректное имя пользователя"],
        "email": ["Некорректная почта"],
        "password": ["Пароли не совпадают"]
    }
    data["profile"] = {
        "login": "red_guy11",
        "username": "Red Guy",
        "email": "red@guy.com",
        "avatar_url": "core/img/avatar.png"
    }
    return render(request, "core/profile.html", data)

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

# Заглушки

def get_data(is_authentificated = False):
    data = {
        "popular_tags": get_tags(),
        "top_users": get_top_users()
    }
    if is_authentificated:
        data["user"] = {
            "is_authenticated": True,
            "username": "Red Guy",
            "avatar_url": "core/img/avatar.png"
        }
    else:
        data["user"] = {
            "is_authenticated": False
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
        "Tyler Durden"
    ]