
from django import forms
from assignments.models import Question
from .models import SubmissionImage


class SubmissionImageForm(forms.ModelForm):

    class Meta:
        model = SubmissionImage
        fields = ['question', 'image']

        widgets = {
            'question': forms.Select(attrs={
                'class': 'form-select'
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/jpeg,image/png'
            })
        }

    def __init__(self, *args, **kwargs):
        assignment = kwargs.pop('assignment', None)
        super().__init__(*args, **kwargs)

        self.fields['question'].queryset = Question.objects.none()

        if assignment:
            self.fields['question'].queryset = Question.objects.filter(
                assignment=assignment
            ).order_by('question_number')

        self.fields['question'].label_from_instance = (
            lambda question: f"Q{question.question_number}: {question.question_text}"
        )

        self.fields['question'].required = True
        self.fields['image'].required = True
