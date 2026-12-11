
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm
from marking.models import AnswerMark


# Student and lecturer registration
def register(request):

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')

    else:
        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# User login
def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if user.role == 'STUDENT':
                return redirect('student_dashboard')

            elif user.role == 'LECTURER':
                return redirect('lecturer_dashboard')

        return render(
            request,
            'accounts/login.html',
            {
                'error': 'Invalid username or password.'
            }
        )

    return render(request, 'accounts/login.html')


# Student dashboard
@login_required
def student_dashboard(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    return render(
        request,
        'accounts/student_dashboard.html'
    )


# Lecturer dashboard
@login_required
def lecturer_dashboard(request):

    if request.user.role != 'LECTURER':
        return redirect('login')

    return render(
        request,
        'accounts/lecturer_dashboard.html'
    )


# Student results page
@login_required
def student_results(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    # Retrieve only marks approved by lecturers
    results = AnswerMark.objects.filter(
        submission__student=request.user,
        status='APPROVED'
    ).select_related(
        'submission__assignment',
        'question'
    ).order_by(
        'submission__assignment__title',
        'question__question_number'
    )

    # Group results by assignment
    assignment_results = {}

    for result in results:

        assignment = result.submission.assignment
        assignment_id = assignment.id

        if assignment_id not in assignment_results:

            assignment_results[assignment_id] = {
                'assignment': assignment,
                'questions': [],
                'total_approved_marks': 0,
                'total_possible_marks': 0
            }

        assignment_results[assignment_id]['questions'].append(
            result
        )

        assignment_results[assignment_id]['total_approved_marks'] += (
            result.approved_marks or 0
        )

        assignment_results[assignment_id]['total_possible_marks'] += (
            result.question.marks or 0
        )

    return render(
        request,
        'accounts/student_results.html',
        {
            'assignment_results': assignment_results.values()
        }
    )


# User logout
@login_required
def logout_view(request):

    logout(request)

    return redirect('login')
