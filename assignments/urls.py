
from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_assignment, name='create_assignment'),
    path( 'student-assignments/', views.student_assignments,name='student_assignments'
),
]
