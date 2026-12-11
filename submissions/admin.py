
from django.contrib import admin
from .models import Submission, SubmissionImage


class SubmissionImageInline(admin.TabularInline):
    model = SubmissionImage
    extra = 0


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'assignment',
        'submitted_at',
        'status',
    )

    list_filter = (
        'status',
        'submitted_at',
    )

    search_fields = (
        'student__username',
        'student__first_name',
        'student__last_name',
        'student__registration_number',
        'assignment__title',
    )

    inlines = [SubmissionImageInline]


@admin.register(SubmissionImage)
class SubmissionImageAdmin(admin.ModelAdmin):

    list_display = (
        'submission',
        'uploaded_at',
    )
