
from django.contrib import admin
from .models import AnswerMark


@admin.register(AnswerMark)
class AnswerMarkAdmin(admin.ModelAdmin):

    list_display = (
        'submission',
        'question',
        'suggested_marks',
        'approved_marks',
        'status',
        'reviewed_by',
    )

    list_filter = ('status',)

    search_fields = (
        'submission__student__username',
        'question__question_text',
    )
