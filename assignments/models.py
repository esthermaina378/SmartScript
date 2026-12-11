
from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.utils import timezone

class Assignment(models.Model):
    lecturer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assignments'
    )

    title = models.CharField(max_length=200)

    instructions = models.TextField()

    deadline = models.DateTimeField()

    marking_scheme = models.FileField(
        upload_to='marking_schemes/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(['pdf'])]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    @property
    def is_closed(self):
        return timezone.now() >= self.deadline


class Question(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question_text = models.TextField()

    marks = models.PositiveIntegerField()

    question_number = models.PositiveIntegerField()

    def __str__(self):
        return f"Question {self.question_number} - {self.assignment.title}"
