
from django.db import models
from django.conf import settings


class Company(models.Model):

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_company'
    )

    name = models.CharField(max_length=150)

    description = models.TextField()

    website = models.URLField(blank=True)

    location = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class RecruiterProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recruiter_profile'
    )

    company = models.ForeignKey(
        Company,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recruiters'
    )

    designation = models.CharField(max_length=100)

    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.user.username
