
from django.db import models
from django.conf import settings
from assignments.models import Assignment, Question


class Submission(models.Model):

    STATUS_CHOICES = [
        ('SUBMITTED', 'Submitted'),
        ('MARKED', 'Marked'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submissions'
    )

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='submissions'
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUBMITTED'
    )

    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'assignment'],
                name='unique_student_assignment_submission'
            )
        ]


class SubmissionImage(models.Model):

    submission = models.ForeignKey(
        Submission,
        on_delete=models.CASCADE,
        related_name='images'
    )

    # The question answered by this photograph
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='submission_images',
        null=True,
        blank=True
    )

    image = models.ImageField(
        upload_to='submissions/'
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    # Text extracted from the handwritten image
    recognized_text = models.TextField(blank=True)

    # OCR recognition confidence
    ocr_confidence = models.FloatField(
        null=True,
        blank=True
    )

    def __str__(self):
        if self.question:
            return f"Image for Question {self.question.question_number}"

        return f"Image for {self.submission}"

    class Meta:
        ordering = ['question__question_number', 'id']
