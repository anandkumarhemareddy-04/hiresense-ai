
from django.shortcuts import (
    render, redirect, get_object_or_404
)

from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST
from django.utils import timezone

from accounts.decorators import role_required
from candidates.models import CandidateProfile
from candidates.services import resume_response
from jobs.models import Job

from .models import Application
from .forms import ApplicationStatusForm


# CANDIDATE APPLIES FOR A JOB

@role_required('candidate')
@require_POST
def apply_job(request, pk):

    profile = CandidateProfile.objects.filter(
        user=request.user
    ).first()

    if profile is None or not profile.resume:

        messages.error(
            request,
            'Complete your profile and upload a resume before applying.'
        )

        return redirect('candidate_profile')

    with transaction.atomic():

        job = get_object_or_404(

            Job.objects.select_for_update(),

            pk=pk,

            is_active=True,

            deadline__gte=timezone.localdate()

        )

        application, created = Application.objects.get_or_create(
            candidate=profile,
            job=job
        )

    if created:

        messages.success(
            request,
            'Job application submitted successfully!'
        )

    else:

        messages.error(
            request,
            'You have already applied for this job.'
        )

    return redirect('my_applications')


# CANDIDATE APPLICATION HISTORY

@role_required('candidate')
def my_applications(request):

    applications = Application.objects.filter(
        candidate__user=request.user
    ).select_related(
        'job__recruiter__company'
    )

    return render(
        request,
        'applications/my_applications.html',
        {'applications': applications}
    )


# RECRUITER VIEWS APPLICANTS

@role_required('recruiter')
def job_applicants(request, pk):

    job = get_object_or_404(
        Job,
        pk=pk,
        recruiter__user=request.user
    )

    applications = job.applications.select_related(
        'candidate__user'
    )

    return render(
        request,
        'applications/applicants.html',
        {
            'job': job,
            'applications': applications,
            'statuses': Application.Status.choices
        }
    )


# RECRUITER UPDATES APPLICATION STATUS

@role_required('recruiter')
@require_POST
def update_status(request, pk):

    application = get_object_or_404(
        Application.objects.select_related('job'),
        pk=pk,
        job__recruiter__user=request.user
    )

    form = ApplicationStatusForm(
        request.POST,
        instance=application
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            'Application status updated successfully!'
        )

    else:

        messages.error(
            request,
            'Invalid application status.'
        )

    return redirect(
        'job_applicants',
        pk=application.job_id
    )


# RECRUITER DOWNLOADS AN APPLICANT RESUME

@role_required('recruiter')
def applicant_resume(request, pk):

    application = get_object_or_404(
        Application.objects.select_related('candidate'),
        pk=pk,
        job__recruiter__user=request.user
    )

    return resume_response(application.candidate)
