from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from recruiters.models import RecruiterProfile


class Job(models.Model):

    class JobType(models.TextChoices):

        FULL_TIME = 'full_time', 'Full Time'
        PART_TIME = 'part_time', 'Part Time'
        INTERNSHIP = 'internship', 'Internship'
        CONTRACT = 'contract', 'Contract'

    recruiter = models.ForeignKey(
        RecruiterProfile,
        on_delete=models.PROTECT,
        related_name='jobs'
    )

    title = models.CharField(max_length=150)

    description = models.TextField()

    required_skills = models.TextField()

    location = models.CharField(max_length=100)

    job_type = models.CharField(
        max_length=20,
        choices=JobType.choices
    )

    experience_required = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        validators=[MinValueValidator(0)]
    )

    salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    posted_date = models.DateTimeField(auto_now_add=True)

    deadline = models.DateField()

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-posted_date']

    @property
    def is_open(self):
        return (
            self.is_active
            and self.deadline >= timezone.localdate()
        )

    def __str__(self):
        return self.title
