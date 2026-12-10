from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import *

User = get_user_model()

class LoginForm(forms.Form):
    username = forms.CharField(label="Логин", max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)

class SignupForm(forms.Form):
    username = forms.CharField(label="Логин", min_length=3, max_length=30)
    email = forms.EmailField(label="Почта")
    name = forms.CharField(label="Имя пользователя", min_length=3, max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)
    password_repeat = forms.CharField(label="Повторите пароль", widget=forms.PasswordInput)
    avatar = forms.ImageField(label="Аватар", required=False)

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("Такой логин уже существует.")
        return username

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_repeat = cleaned_data.get("password_repeat")
        if password and password_repeat and password != password_repeat:
            self.add_error("password_repeat", "Пароли не совпадают.")
        return cleaned_data

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"]
        )
        Profile.objects.create(
            user=user,
            name=self.cleaned_data["name"],
            avatar_url=self.cleaned_data.get("avatar")
        )
        return user

class ProfileForm(forms.ModelForm):
    login = forms.CharField(label="Логин", max_length=30, min_length=3)
    email = forms.EmailField(label="Email")
    old_password = forms.CharField(label="Текущий пароль", required=False, widget=forms.PasswordInput)
    new_password = forms.CharField(label="Новый пароль", required=False, widget=forms.PasswordInput)
    new_password_repeat = forms.CharField(label="Повторите новый пароль", required=False, widget=forms.PasswordInput)

    class Meta:
        model = Profile
        fields = ("name", "avatar_url")
        labels = {"name": "Имя пользователя", "avatar_url": "Фотография"}

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.fields["login"].initial = self.user.username
        self.fields["email"].initial = self.user.email

    def clean_login(self):
        login = self.cleaned_data["login"]
        if User.objects.filter(username__iexact=login).exclude(pk=self.user.pk).exists():
            raise ValidationError("Логин уже занят.")
        return login

    def clean(self):
        cleaned_data = super().clean()
        old_password = cleaned_data.get("old_password")
        new_password = cleaned_data.get("new_password")
        new_password_repeat = cleaned_data.get("new_password_repeat")
        if new_password or new_password_repeat:
            if not old_password:
                self.add_error("old_password", "Введите текущий пароль.")
            elif not self.user.check_password(old_password):
                self.add_error("old_password", "Неверный пароль.")
            if new_password != new_password_repeat:
                self.add_error("new_password_repeat", "Пароли не совпадают.")
            if new_password:
                try:
                    validate_password(new_password, user=self.user)
                except ValidationError as error:
                    self.add_error("new_password", error)
        return cleaned_data

    def save(self, commit=True):
        profile = super().save(commit=False)
        self.user.username = self.cleaned_data["login"]
        self.user.email = self.cleaned_data["email"]
        new_password = self.cleaned_data.get("new_password")
        if new_password:
            self.user.set_password(new_password)
        if commit:
            self.user.save()
            profile.save()
        return profile
