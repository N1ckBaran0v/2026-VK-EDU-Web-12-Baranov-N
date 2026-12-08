from django import forms
from django.utils.text import slugify

from .models import Question, Answer, Tag

class QuestionForm(forms.ModelForm):
    tags_text = forms.CharField(
        label="Теги",
        required=False,
        help_text="Укажите не более 3 тегов через запятую.",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Например: react, frontend, javascript"})
    )

    def __init__(self, *args, profile=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.profile = profile
    
    class Meta:
        model = Question
        fields = ["title", "description"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Сформулируйте вопрос кратко и понятно",
                "maxlength": 50
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 8,
                "placeholder": "Опишите проблему подробнее...",
                "maxlength": 1000
            }),
        }

    def clean_tags_text(self):
        value = self.cleaned_data.get("tags_text", "")
        tags = list(dict.fromkeys(tag.strip().lower() for tag in value.split(",") if tag.strip()))
        if len(tags) > 3:
            raise forms.ValidationError("Можно указать не более 3 тегов.")
        for tag in tags:
            if len(tag) > 20:
                raise forms.ValidationError("Название тега не должно превышать 20 символов.")
        return tags

    def save(self, commit=True):
        question = super().save(commit=False)
        question.profile = self.profile
        if commit:
            question.save()
            self.save_m2m()
            tags = []
            for name in self.cleaned_data["tags_text"]:
                tag, _ = Tag.objects.get_or_create(name=name, defaults={"slug": slugify(name)})
                tags.append(tag)
            question.tags.set(tags)
        return question

class AnswerForm(forms.ModelForm):
    def __init__(self, *args, question=None, profile=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.question = question
        self.profile = profile

    def save(self, commit=True):
        answer = super().save(commit=False)
        answer.question = self.question
        answer.profile = self.profile
        answer.is_correct = False
        if commit:
            answer.save()
        return answer

    class Meta:
        model = Answer
        fields = ["content"]
        labels = {"content": "Текст ответа"}
        widgets = {
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Напишите ваш ответ...",
                "maxlength": 1000
            }),
        }

    def save(self, commit=True):
        answer = super().save(commit=False)
        if commit:
            answer.save()
        return answer