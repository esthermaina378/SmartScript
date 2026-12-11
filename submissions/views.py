
import os
import mimetypes
import requests

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.forms import modelformset_factory
from django.utils import timezone
from django.db import transaction

from assignments.models import Assignment
from .models import Submission, SubmissionImage
from .forms import SubmissionImageForm

from marking.nyckel import check_handwriting


# Extract handwritten text using CursiveToText
def extract_handwriting_text(image_file):

    api_key = os.getenv('CURSIVETOTEXT_API_KEY')

    if not api_key:
        raise ValueError("OCR API key is not configured.")

    image_file.seek(0)

    content_type = (
        mimetypes.guess_type(image_file.name)[0]
        or 'application/octet-stream'
    )

    response = requests.post(
        'https://www.cursivetotext.com/api/v1/recognize',
        headers={
            'Authorization': f'Bearer {api_key}'
        },
        files={
            'image': (
                image_file.name,
                image_file,
                content_type
            )
        },
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    recognized_text = result.get('text', '').strip()
    confidence = result.get('confidence')

    if not recognized_text:
        raise ValueError("No readable handwriting was detected.")

    return recognized_text, confidence


# Display the submission page
def render_submission_page(request, assignment, image_formset):

    return render(
        request,
        'submissions/submit_assignment.html',
        {
            'assignment': assignment,
            'image_formset': image_formset,
        }
    )


@login_required
def submit_assignment(request, assignment_id):

    if request.user.role != 'STUDENT':
        return HttpResponseForbidden(
            "Only students can submit assignments."
        )

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id
    )

    if timezone.now() >= assignment.deadline:
        return HttpResponseForbidden(
            "This assignment is closed. Submissions are no longer accepted."
        )

    existing_submission = Submission.objects.filter(
        student=request.user,
        assignment=assignment
    ).first()

    if existing_submission:
        messages.info(
            request,
            "You have already submitted this assignment."
        )
        return redirect('student_assignments')

    # One initial photograph row.
    # Additional rows will be added through the student page.
    ImageFormSet = modelformset_factory(
        SubmissionImage,
        form=SubmissionImageForm,
        extra=1,
        can_delete=False
    )

    if request.method == 'POST':

        image_formset = ImageFormSet(
            request.POST,
            request.FILES,
            queryset=SubmissionImage.objects.none(),
            form_kwargs={
                'assignment': assignment
            }
        )

        if image_formset.is_valid():

            images = image_formset.save(commit=False)

            if not images:

                messages.error(
                    request,
                    "Please upload at least one photograph."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            # Confirm that every image belongs to a question
            # in this assignment.
            for image in images:

                if (
                    not image.question_id
                    or image.question.assignment_id != assignment.id
                ):

                    messages.error(
                        request,
                        "Please select a valid question for every photograph."
                    )

                    return render_submission_page(
                        request,
                        assignment,
                        image_formset
                    )

            printed_found = False
            uncertain_found = False

            # STEP 1: Verify all photographs using Nyckel
            try:

                for image in images:

                    result = check_handwriting(image.image)

                    image.image.seek(0)

                    prediction = str(
                        result.get("labelName") or ""
                    ).strip().lower()

                    if prediction == "printed text":

                        printed_found = True
                        break

                    elif prediction != "handwriting":

                        uncertain_found = True

            except requests.RequestException:

                messages.error(
                    request,
                    "Handwriting verification is unavailable. Please try again."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            except Exception:

                messages.error(
                    request,
                    "We could not verify your images. Please try again."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            if printed_found:

                messages.error(
                    request,
                    "Submission rejected. Upload handwritten work."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            # STEP 2: Extract text from every photograph
            try:

                for image in images:

                    recognized_text, confidence = (
                        extract_handwriting_text(image.image)
                    )

                    image.recognized_text = recognized_text
                    image.ocr_confidence = confidence

                    image.image.seek(0)

            except requests.RequestException:

                messages.error(
                    request,
                    "Handwriting text extraction is unavailable. Please try again."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            except (ValueError, TypeError):

                messages.error(
                    request,
                    "We could not extract text from your images. Please check the image quality and try again."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            except Exception:

                messages.error(
                    request,
                    "An error occurred while processing your images. Please try again."
                )

                return render_submission_page(
                    request,
                    assignment,
                    image_formset
                )

            # STEP 3: Save submission and photographs together
            with transaction.atomic():

                submission = Submission.objects.create(
                    student=request.user,
                    assignment=assignment
                )

                for image in images:

                    image.submission = submission
                    image.save()

            if uncertain_found:

                messages.warning(
                    request,
                    "Submission received. Please wait for the lecturer to review your pages."
                )

            else:

                messages.success(
                    request,
                    "Handwritten assignment submitted successfully!"
                )

            return redirect('student_assignments')

        else:

            messages.error(
                request,
                "Please correct the errors and check that every photograph has a question selected."
            )

    else:

        image_formset = ImageFormSet(
            queryset=SubmissionImage.objects.none(),
            form_kwargs={
                'assignment': assignment
            }
        )

    return render_submission_page(
        request,
        assignment,
        image_formset
    )


@login_required
def lecturer_submissions(request):

    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can view student submissions."
        )

    assignments = Assignment.objects.filter(
        lecturer=request.user
    ).prefetch_related(
        'submissions__student',
        'submissions__images'
    ).order_by('-created_at')

    return render(
        request,
        'submissions/lecturer_submissions.html',
        {
            'assignments': assignments
        }
    )


@login_required
def view_submission(request, submission_id):

    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can view submissions."
        )

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        assignment__lecturer=request.user
    )

    return render(
        request,
        'submissions/view_submission.html',
        {
            'submission': submission
        }
    )
