
from django.urls import path
from . import views

urlpatterns = [
    path(
        'submit/<int:assignment_id>/',
        views.submit_assignment,
        name='submit_assignment'
    ),
    path(
        'lecturer-submissions/',
        views.lecturer_submissions,
        name='lecturer_submissions'
    ),
    path(
        'view-submission/<int:submission_id>/',
        views.view_submission,
        name='view_submission'
    ),
]
