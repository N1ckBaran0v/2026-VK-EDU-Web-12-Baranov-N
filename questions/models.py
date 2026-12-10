from django.db import models
from django.db.models import Subquery, OuterRef, IntegerField, Value
from django.db.models.functions import Coalesce
from django.db.models.aggregates import Count, Sum

from core.models import Profile

# Create your models here.

class Tag(models.Model):
    name = models.TextField(verbose_name="название тега", max_length=20, unique=True)
    slug = models.TextField(verbose_name="ссылка на тег", max_length=20, unique=True)

    class Meta:
        verbose_name="Тег"
        verbose_name_plural="Теги"

    def __str__(self):
        return f"{self.name}"

class DefaultModel(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.SET_NULL, verbose_name="автор", null=True)
    created_at = models.DateTimeField(verbose_name="время создания", auto_now_add=True)

    class Meta:
        abstract = True

class QuestionManager(models.Manager):
    def get_queryset(self):
        rating_sub = (
            QuestionLike.objects
            .filter(question=OuterRef("pk"))
            .values("question")             
            .annotate(s=Sum("value"))           
            .values("s")[:1]                    
        )

        answers_sub = (
            Answer.objects
            .filter(question=OuterRef("pk"))
            .values("question")
            .annotate(c=Count("pk"))
            .values("c")[:1]
        )

        queryset = (
            super().get_queryset()
            .annotate(
                rating=Coalesce(
                    Subquery(rating_sub, output_field=IntegerField()),
                    Value(0),
                ),
                answers_count=Coalesce(
                    Subquery(answers_sub, output_field=IntegerField()),
                    Value(0),
                ),
            )
            .select_related("profile")
            .prefetch_related("tags")
        )

        return queryset

    def get_for_user(self, profile=None):
        queryset = self.get_queryset()
        if profile:
            user_vote = Subquery(
                QuestionLike.objects.filter(
                    question=OuterRef("pk"),
                    profile=profile,
                ).values("value")[:1],
                output_field=IntegerField(),
            )
            queryset = queryset.annotate(user_vote=Coalesce(user_vote, 0))
        return queryset

    def get_new(self, profile=None):
        return self.get_for_user(profile).order_by("-created_at")

    def get_hot(self, profile=None):
        return self.get_for_user(profile).order_by("-rating", "-created_at")

    def get_by_tag(self, tag, profile=None):
        return self.get_for_user(profile).filter(tags__slug=tag).order_by("-created_at")

class Question(DefaultModel):
    title = models.TextField(verbose_name="заголовок вопроса", max_length=50)
    description = models.TextField(verbose_name="описание вопроса", max_length=1000)
    tags = models.ManyToManyField(Tag, verbose_name="теги", blank=True)

    objects = QuestionManager()

    class Meta:
        verbose_name="Вопрос"
        verbose_name_plural="Вопросы"

    def __str__(self):
        return f"Вопрос {self.pk} \"{self.title}\""

class AnswerManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().annotate(
            rating=Sum("answerlike__value", default=0)
        ).select_related("profile").order_by("-rating", "-created_at");

    def get_for_user(self, profile=None):
        queryset = self.get_queryset()
        if profile:
            user_vote = Subquery(
                AnswerLike.objects.filter(
                    answer=OuterRef("pk"),
                    profile=profile,
                ).values("value")[:1],
                output_field=IntegerField(),
            )
            queryset = queryset.annotate(user_vote=Coalesce(user_vote, 0))
        return queryset

    def get_by_question(self, question, profile=None):
        return self.get_for_user(profile).filter(question=question)

class Answer(DefaultModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="вопрос")
    content = models.TextField(verbose_name="текст ответа", max_length=1000)
    is_correct = models.BooleanField(verbose_name="ответ правильный")

    objects = AnswerManager()

    class Meta:
        verbose_name="Ответ"
        verbose_name_plural="Ответы"

    def __str__(self):
        return f"Ответ {self.pk} от {self.profile.name}"

class LikeModel(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.SET_NULL, verbose_name="автор", null=True)
    value = models.IntegerField(verbose_name="значение", choices=[(1, "лайк"), (-1, "дизлайк")], default = 1)
    
    class Meta:
        abstract = True

class QuestionLike(LikeModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="вопрос")

    class Meta:
        constraints = [models.UniqueConstraint(name="user_question_like", fields=["profile", "question"])]
        verbose_name="Лайк на вопрос"
        verbose_name_plural="Лайки на вопросы"

    def __str__(self):
        return f"Реакция от {self.profile.name} на вопрос от {self.question.profile.name}"

class AnswerLike(LikeModel):
    answer = models.ForeignKey(Answer, on_delete=models.CASCADE, verbose_name="ответ")

    class Meta:
        constraints = [models.UniqueConstraint(name="user_answer_like", fields=["profile", "answer"])]
        verbose_name="Лайк на ответ"
        verbose_name_plural="Лайки на ответы"

    def __str__(self):
        return f"Реакция от {self.profile.name} на ответ от {self.answer.profile.name}"