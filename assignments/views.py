
from django.shortcuts import render, redirect
from django.forms import modelformset_factory
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .forms import AssignmentForm, QuestionForm
from .models import Question, Assignment
from submissions.models import Submission


@login_required
def create_assignment(request):

    # Only lecturers can create assignments
    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can create assignments."
        )

    QuestionFormSet = modelformset_factory(
        Question,
        form=QuestionForm,
        extra=1,
        can_delete=False
    )

    if request.method == 'POST':

        assignment_form = AssignmentForm(request.POST, request.FILES)

        question_formset = QuestionFormSet(
            request.POST,
            queryset=Question.objects.none()
        )

        if assignment_form.is_valid() and question_formset.is_valid():

            assignment = assignment_form.save(commit=False)
            assignment.lecturer = request.user
            assignment.save()

            questions = question_formset.save(commit=False)

            for number, question in enumerate(questions, start=1):
                question.assignment = assignment
                question.question_number = number
                question.save()

            messages.success(
                request,
                'Assignment created successfully!'
            )

            return redirect('create_assignment')

    else:
        assignment_form = AssignmentForm()

        question_formset = QuestionFormSet(
            queryset=Question.objects.none()
        )

    return render(request, 'assignments/create_assignment.html', {
        'assignment_form': assignment_form,
        'question_formset': question_formset,
        'question_empty_form': question_formset.empty_form,
    })


@login_required
def student_assignments(request):

    if request.user.role != 'STUDENT':
        return HttpResponseForbidden(
            "You are not authorized to view this page."
        )

    assignments = Assignment.objects.all().order_by('deadline')

    # Check whether the student has submitted each assignment
    for assignment in assignments:

        assignment.student_submission = Submission.objects.filter(
            student=request.user,
            assignment=assignment
        ).first()

    return render(
        request,
        'assignments/student_assignments.html',
        {'assignments': assignments}
    )
