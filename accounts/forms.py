
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):

    ROLE_CHOICES = [
        ('STUDENT', 'Student'),
        ('LECTURER', 'Lecturer'),
    ]

    email = forms.EmailField(required=True)

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

    registration_number = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your registration number'
        })
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'role',
            'registration_number',
            'password1',
            'password2',
        ]

    def clean(self):
        cleaned_data = super().clean()

        role = cleaned_data.get('role')
        registration_number = cleaned_data.get('registration_number')

        if role == 'STUDENT' and not registration_number:
            self.add_error(
                'registration_number',
                'Registration number is required for students.'
            )

        # Store an empty lecturer registration number as NULL.
        if not registration_number:
            cleaned_data['registration_number'] = None

        return cleaned_data
