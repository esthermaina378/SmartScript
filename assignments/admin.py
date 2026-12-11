from django.contrib import admin
from .models import Assignment, Question
class QuestionInline(admin.TabularInline):    
    model = Question
    extra = 1


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'lecturer',
        'deadline',
        'created_at',
    )

    list_filter = ('created_at',)

    search_fields = ('title', 'instructions')

    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):

    list_display = (
        'assignment',
        'question_number',
        'marks',
    )
# Register your models here.
