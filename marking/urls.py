from django.urls import path
from . import views

urlpatterns = [
    path(
        'view-scheme/<int:assignment_id>/',
        views.view_marking_scheme,
        name='view_marking_scheme'
    ),

    path(
        'review/<int:submission_id>/',
        views.review_marks,
        name='review_marks'
    ),

    path(
        'save-answer/<int:submission_id>/',
        views.save_answer,
        name='save_answer'
    ),

    path(
        'generate-ai-marks/<int:submission_id>/',
        views.generate_ai_marks,
        name='generate_ai_marks'
    ),
]