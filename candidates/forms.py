from django import forms
from django.core.files.uploadedfile import UploadedFile
from pypdf import PdfReader
from .models import CandidateProfile


class CandidateProfileForm(forms.ModelForm):

    class Meta:

        model = CandidateProfile

        fields = [
            'phone',
            'education',
            'skills',
            'experience',
            'location',
            'resume',
            'github_url',
            'linkedin_url'
        ]

        widgets = {
            'skills': forms.Textarea(attrs={'rows': 4}),
            'resume': forms.FileInput(
                attrs={'accept': '.pdf'}
            )
        }

        labels = {
            'experience': 'Experience in Years',
            'resume': 'Resume (PDF, maximum 5 MB)',
        }

    def clean_resume(self):

        resume = self.cleaned_data.get('resume')

        # Existing resume or no new upload
        if not isinstance(resume, UploadedFile):
            return resume

        if not resume.name.lower().endswith('.pdf'):
            raise forms.ValidationError(
                'Only PDF resumes are allowed.'
            )

        if resume.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                'Resume size must not exceed 5 MB.'
            )

        try:

            if resume.read(5) != b'%PDF-':
                raise forms.ValidationError(
                    'The uploaded file is not a valid PDF.'
                )

            resume.seek(0)

            reader = PdfReader(resume)

            if reader.is_encrypted:
                raise forms.ValidationError(
                    'Password-protected PDFs are not allowed.'
                )

            if len(reader.pages) == 0:
                raise forms.ValidationError(
                    'The PDF does not contain any pages.'
                )

        except forms.ValidationError:
            raise

        except Exception:
            raise forms.ValidationError(
                'Unable to read the PDF file.'
            )

        finally:
            resume.seek(0)

        return resume
