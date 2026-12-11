
import os
import json
import re

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.utils import timezone
from django.db.models import Sum
from django.urls import reverse

from assignments.models import Assignment, Question
from submissions.models import Submission, SubmissionImage
from .models import AnswerMark

from google import genai
import pymupdf


# Redirect to the specific question being updated
def redirect_to_question(submission, question_id):
    review_url = reverse(
        'review_marks',
        args=[submission.id]
    )

    return redirect(
        f"{review_url}#question-{question_id}"
    )


# Format OCR text while preserving its original line breaks
def format_ocr_text(text):

    if not text:
        return ""

    text = text.replace('\r\n', '\n').replace('\r', '\n')

    lines = []

    for line in text.split('\n'):
        cleaned_line = re.sub(r'[ \t]+', ' ', line).strip()
        lines.append(cleaned_line)

    text = '\n'.join(lines)

    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


# Extract text from the uploaded marking scheme PDF
def extract_marking_scheme_text(pdf_path):

    extracted_text = ""

    document = pymupdf.open(pdf_path)

    try:
        for page in document:
            extracted_text += page.get_text() + "\n"
    finally:
        document.close()

    return extracted_text


# Save lecturer-corrected answers
@login_required
def save_answer(request, submission_id):

    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can edit answers."
        )

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        assignment__lecturer=request.user
    )

    if request.method != 'POST':
        return redirect(
            'review_marks',
            submission_id=submission.id
        )

    result = get_object_or_404(
        AnswerMark,
        id=request.POST.get('result_id'),
        submission=submission
    )

    if result.status == 'APPROVED':

        messages.error(
            request,
            "Approved answers cannot be edited here."
        )

    else:

        answer = request.POST.get(
            'recognized_answer',
            ''
        ).strip()

        if not answer:

            messages.error(
                request,
                "The student's answer cannot be empty."
            )

        else:

            result.recognized_answer = answer
            result.suggested_marks = None
            result.ai_feedback = ''
            result.save()

            messages.success(
                request,
                "Answer saved",
                extra_tags=f"answer-saved-{result.question_id}"
            )

    return redirect_to_question(
        submission,
        result.question_id
    )


# Generate AI marking suggestions using Gemini
@login_required
def generate_ai_marks(request, submission_id):

    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can generate marks."
        )

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        assignment__lecturer=request.user
    )

    if request.method != 'POST':
        return redirect(
            'review_marks',
            submission_id=submission.id
        )

    result = get_object_or_404(
        AnswerMark,
        id=request.POST.get('result_id'),
        submission=submission
    )

    if result.status == 'APPROVED':

        messages.error(
            request,
            "These marks have already been approved."
        )

        return redirect_to_question(
            submission,
            result.question_id
        )

    if not (result.recognized_answer or '').strip():

        messages.error(
            request,
            "Please enter and save the student's answer first."
        )

        return redirect_to_question(
            submission,
            result.question_id
        )

    assignment = submission.assignment

    if not assignment.marking_scheme:

        messages.error(
            request,
            "This assignment has no marking scheme."
        )

        return redirect_to_question(
            submission,
            result.question_id
        )

    api_key = os.getenv('GEMINI_API_KEY')

    if not api_key:

        messages.error(
            request,
            "Gemini API key was not found."
        )

        return redirect_to_question(
            submission,
            result.question_id
        )

    try:

        scheme_text = extract_marking_scheme_text(
            assignment.marking_scheme.path
        )

        if not scheme_text.strip():

            messages.error(
                request,
                "The marking scheme contains no readable text."
            )

            return redirect_to_question(
                submission,
                result.question_id
            )

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are an educational marking assistant.

Assess the student's answer using the lecturer's marking scheme.

ASSIGNMENT:
{assignment.title}

QUESTION:
{result.question.question_text}

MAXIMUM MARKS:
{result.question.marks}

MARKING SCHEME:
{scheme_text}

STUDENT'S CORRECTED ANSWER:
{result.recognized_answer}

INSTRUCTIONS:
1. Compare the answer with the marking scheme.
2. Award marks only for correct and relevant points.
3. Give partial marks where appropriate.
4. Never award more than the maximum marks.
5. Do not invent information that the student did not provide.
6. Explain briefly why the suggested marks were awarded.
7. If the answer is unclear or insufficient, mention this.

Return ONLY valid JSON in this format:

{{
    "suggested_marks": 0,
    "ai_feedback": "Brief explanation of the assessment."
}}
"""

        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=prompt,
            config={
                'response_mime_type': 'application/json'
            }
        )

        ai_result = json.loads(response.text)

        suggested_marks = int(
            ai_result['suggested_marks']
        )

        ai_feedback = str(
            ai_result['ai_feedback']
        ).strip()

        if not 0 <= suggested_marks <= result.question.marks:
            raise ValueError(
                "AI returned marks outside the allowed range."
            )

        if not ai_feedback:
            raise ValueError(
                "AI returned empty feedback."
            )

        result.suggested_marks = suggested_marks
        result.ai_feedback = ai_feedback
        result.save()

        messages.success(
            request,
            "AI marks generated",
            extra_tags=f"ai-generated-{result.question_id}"
        )

    except Exception as e:

        print("Gemini marking error:", str(e))

        messages.error(
            request,
            "Unable to generate AI marks. Please try again."
        )

    return redirect_to_question(
        submission,
        result.question_id
    )


# Allow lecturers to view their marking schemes
@login_required
def view_marking_scheme(request, assignment_id):

    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can view marking schemes."
        )

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id,
        lecturer=request.user
    )

    if not assignment.marking_scheme:

        return render(
            request,
            'marking/view_marking_scheme.html',
            {
                'assignment': assignment,
                'error': 'No marking scheme has been uploaded.'
            }
        )

    try:

        extracted_text = extract_marking_scheme_text(
            assignment.marking_scheme.path
        )

        if not extracted_text.strip():

            error = (
                'No readable text was found. '
                'This may be a scanned PDF.'
            )

        else:

            error = None

    except Exception:

        extracted_text = ''

        error = (
            'Unable to read this PDF. '
            'Please check the uploaded file.'
        )

    return render(
        request,
        'marking/view_marking_scheme.html',
        {
            'assignment': assignment,
            'extracted_text': extracted_text,
            'error': error
        }
    )


# Allow lecturers to review and approve marking results
@login_required
def review_marks(request, submission_id):

    if request.user.role != 'LECTURER':
        return HttpResponseForbidden(
            "Only lecturers can review marks."
        )

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        assignment__lecturer=request.user
    )

    # Collect OCR text from photographs, grouped by question
    ocr_text_by_question = {}

    submission_images = SubmissionImage.objects.filter(
        submission=submission,
        question__isnull=False
    ).order_by('id')

    for image in submission_images:

        recognized_text = image.recognized_text or ''

        if recognized_text.strip():

            question_id = image.question_id

            if question_id not in ocr_text_by_question:
                ocr_text_by_question[question_id] = []

            ocr_text_by_question[question_id].append(
                format_ocr_text(recognized_text)
            )

    # Create a marking record for every assignment question
    questions = Question.objects.filter(
        assignment=submission.assignment
    ).order_by('question_number')

    for question in questions:

        combined_text = "\n\n".join(
            ocr_text_by_question.get(question.id, [])
        )

        result, created = AnswerMark.objects.get_or_create(
            submission=submission,
            question=question,
            defaults={
                'recognized_answer': combined_text
            }
        )

        # Populate older empty records without overwriting
        # answers that the lecturer has already corrected
        if (
            not created
            and not (result.recognized_answer or '').strip()
            and combined_text
        ):

            result.recognized_answer = combined_text

            result.save(
                update_fields=['recognized_answer']
            )

    # Process the lecturer's approval form
    if request.method == 'POST':

        result_id = request.POST.get('result_id')

        marks_value = request.POST.get(
            'approved_marks'
        )

        feedback = request.POST.get(
            'lecturer_feedback',
            ''
        ).strip()

        result = get_object_or_404(
            AnswerMark,
            id=result_id,
            submission=submission
        )

        if result.status == 'APPROVED':

            messages.info(
                request,
                'These marks have already been approved.'
            )

        else:

            try:

                final_marks = int(marks_value)

                if (
                    final_marks < 0
                    or final_marks > result.question.marks
                ):

                    messages.error(
                        request,
                        f"Marks must be between 0 and "
                        f"{result.question.marks}."
                    )

                else:

                    result.approved_marks = final_marks
                    result.lecturer_feedback = feedback
                    result.status = 'APPROVED'
                    result.reviewed_by = request.user
                    result.reviewed_at = timezone.now()

                    result.save()

                    messages.success(
                        request,
                        "Marks approved",
                        extra_tags=f"marks-approved-{result.question_id}"
                    )

            except (TypeError, ValueError):

                messages.error(
                    request,
                    'Please enter a valid mark.'
                )

        return redirect_to_question(
            submission,
            result.question_id
        )

    # Retrieve all question marking results
    answer_marks = AnswerMark.objects.filter(
        submission=submission
    ).select_related(
        'question'
    ).order_by(
        'question__question_number'
    )

    # Calculate total approved marks
    total_approved_marks = (
        answer_marks.filter(status='APPROVED')
        .aggregate(total=Sum('approved_marks'))['total'] or 0
    )

    # Calculate maximum possible marks
    total_possible_marks = (
        answer_marks.aggregate(
            total=Sum('question__marks')
        )['total'] or 0
    )

    # Check whether every question has been approved
    all_questions_approved = (
        answer_marks.exists()
        and not answer_marks.exclude(status='APPROVED').exists()
    )

    return render(
        request,
        'marking/review_marks.html',
        {
            'submission': submission,
            'answer_marks': answer_marks,
            'total_approved_marks': total_approved_marks,
            'total_possible_marks': total_possible_marks,
            'all_questions_approved': all_questions_approved,
        }
    )
