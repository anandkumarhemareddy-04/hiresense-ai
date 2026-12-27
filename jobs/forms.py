from django import forms
from django.utils import timezone
from .models import Job


class JobForm(forms.ModelForm):

    class Meta:

        model = Job

        fields = [
            'title',
            'description',
            'required_skills',
            'location',
            'job_type',
            'experience_required',
            'salary_min',
            'salary_max',
            'deadline',
            'is_active'
        ]

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 5}
            ),

            'required_skills': forms.Textarea(
                attrs={'rows': 3}
            ),

            'deadline': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            )
        }

        labels = {
            'experience_required': 'Experience Required (Years)',
            'salary_min': 'Minimum Annual Salary (INR)',
            'salary_max': 'Maximum Annual Salary (INR)'
        }

    def clean(self):

        cleaned_data = super().clean()

        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')
        deadline = cleaned_data.get('deadline')
        is_active = cleaned_data.get('is_active')

        if salary_min is not None and salary_max is not None:

            if salary_min > salary_max:

                self.add_error(
                    'salary_max',
                    'Maximum salary must be greater than or equal to minimum salary.'
                )

        if deadline and is_active:

            if deadline < timezone.localdate():

                self.add_error(
                    'deadline',
                    'An active job cannot have a past deadline.'
                )

        return cleaned_data
