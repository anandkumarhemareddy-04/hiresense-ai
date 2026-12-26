from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegistrationForm(UserCreationForm):

    first_name = forms.CharField(
        max_length=150,
        required=True
    )

    last_name = forms.CharField(
        max_length=150,
        required=True
    )

    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = (
            'first_name',
            'last_name',
            'username',
            'email',
            'password1',
            'password2',
        )

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email


class CandidateRegistrationForm(RegistrationForm):

    def save(self, commit=True):

        user = super().save(commit=False)

        user.role = 'candidate'

        if commit:
            user.save()

        return user


class RecruiterRegistrationForm(RegistrationForm):

    def save(self, commit=True):

        user = super().save(commit=False)

        user.role = 'recruiter'

        if commit:
            user.save()

        return user
