from uuid import uuid4
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


def resume_upload_path(instance, filename):
    return f'resumes/{instance.user_id}/{uuid4().hex}.pdf'


class CandidateProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='candidate_profile'
    )

    phone = models.CharField(max_length=15)

    education = models.CharField(max_length=255)

    skills = models.TextField()

    experience = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        validators=[MinValueValidator(0)]
    )

    location = models.CharField(max_length=100)

    resume = models.FileField(
        upload_to=resume_upload_path,
        blank=True
    )

    github_url = models.URLField(blank=True)

    linkedin_url = models.URLField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username
