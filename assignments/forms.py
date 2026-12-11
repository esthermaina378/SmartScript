
from django import forms
from .models import Assignment, Question



class AssignmentForm(forms.ModelForm):

    class Meta:
        model = Assignment
        fields = ['title', 'instructions', 'deadline', 'marking_scheme']

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter assignment title'
            }),

            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter assignment instructions'
            }),

            'deadline': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),

            'marking_scheme': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf'
            }),
        }



class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_text', 'marks']
        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter question'
            }),
            'marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
        }