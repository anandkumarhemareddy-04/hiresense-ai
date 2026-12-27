from django import forms
from .models import Company, RecruiterProfile


class CompanyForm(forms.ModelForm):

    class Meta:

        model = Company

        fields = [
            'name',
            'description',
            'website',
            'location'
        ]

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 4}
            )
        }


class RecruiterProfileForm(forms.ModelForm):

    class Meta:

        model = RecruiterProfile

        fields = [
            'designation',
            'phone'
        ]
