from django.db import models
from candidates.models import CandidateProfile
from jobs.models import Job


class Application(models.Model):

    class Status(models.TextChoices):

        APPLIED = 'applied', 'Applied'

        UNDER_REVIEW = 'under_review', 'Under Review'

        SHORTLISTED = 'shortlisted', 'Shortlisted'

        INTERVIEW = 'interview', 'Interview'

        SELECTED = 'selected', 'Selected'

        REJECTED = 'rejected', 'Rejected'

    candidate = models.ForeignKey(
        CandidateProfile,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.PROTECT,
        related_name='applications'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.APPLIED
    )

    applied_date = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:

        ordering = ['-applied_date']

        constraints = [
            models.UniqueConstraint(
                fields=['candidate', 'job'],
                name='unique_candidate_job_application'
            )
        ]

    def __str__(self):
        return f'{self.candidate.user.username} - {self.job.title}'
