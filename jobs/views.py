
from django.shortcuts import (
    render, redirect, get_object_or_404
)

from django.contrib import messages
from django.db.models import Q, Count
from django.db.models.deletion import ProtectedError
from django.http import Http404
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from recruiters.models import RecruiterProfile
from applications.models import Application

from .models import Job
from .forms import JobForm


# CREATE JOB

@role_required('recruiter')
def create_job(request):

    recruiter = RecruiterProfile.objects.filter(
        user=request.user,
        company__isnull=False
    ).first()

    if recruiter is None:

        messages.error(
            request,
            'Complete your recruiter and company profile first.'
        )

        return redirect('recruiter_profile')

    if request.method == 'POST':

        form = JobForm(request.POST)

        if form.is_valid():

            job = form.save(commit=False)

            job.recruiter = recruiter

            job.save()

            messages.success(
                request,
                'Job posted successfully!'
            )

            return redirect('manage_jobs')

    else:

        form = JobForm()

    return render(
        request,
        'jobs/job_form.html',
        {
            'form': form,
            'page_title': 'Post a New Job'
        }
    )


# READ RECRUITER JOBS

@role_required('recruiter')
def manage_jobs(request):

    jobs = Job.objects.filter(
        recruiter__user=request.user
    ).select_related(
        'recruiter__company'
    ).annotate(
        application_count=Count('applications')
    )

    return render(
        request,
        'jobs/manage_jobs.html',
        {'jobs': jobs}
    )


# UPDATE JOB

@role_required('recruiter')
def edit_job(request, pk):

    job = get_object_or_404(
        Job,
        pk=pk,
        recruiter__user=request.user
    )

    if request.method == 'POST':

        form = JobForm(
            request.POST,
            instance=job
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Job updated successfully!'
            )

            return redirect('manage_jobs')

    else:

        form = JobForm(instance=job)

    return render(
        request,
        'jobs/job_form.html',
        {
            'form': form,
            'page_title': 'Edit Job'
        }
    )


# DELETE JOB

@role_required('recruiter')
@require_POST
def delete_job(request, pk):

    job = get_object_or_404(
        Job,
        pk=pk,
        recruiter__user=request.user
    )

    try:

        job.delete()

        messages.success(
            request,
            'Job deleted successfully!'
        )

    except ProtectedError:

        messages.error(
            request,
            'This job has applications. Edit the job and deactivate it instead.'
        )

    return redirect('manage_jobs')


# SEARCH AND BROWSE JOBS

@role_required('candidate')
def job_list(request):

    jobs = Job.objects.filter(
        is_active=True,
        deadline__gte=timezone.localdate()
    ).select_related(
        'recruiter__company'
    )

    query = request.GET.get('q', '').strip()

    job_type = request.GET.get('job_type', '')

    if query:

        jobs = jobs.filter(

            Q(title__icontains=query)
            |
            Q(location__icontains=query)
            |
            Q(required_skills__icontains=query)
            |
            Q(recruiter__company__name__icontains=query)

        )

    if job_type in Job.JobType.values:

        jobs = jobs.filter(
            job_type=job_type
        )

    return render(
        request,
        'jobs/job_list.html',
        {
            'jobs': jobs,
            'query': query,
            'selected_type': job_type,
            'job_types': Job.JobType.choices
        }
    )


# JOB DETAIL

@role_required('candidate')
def job_detail(request, pk):

    job = get_object_or_404(
        Job.objects.select_related(
            'recruiter__company'
        ),
        pk=pk
    )

    has_applied = Application.objects.filter(
        candidate__user=request.user,
        job=job
    ).exists()

    if not job.is_open and not has_applied:
        raise Http404('This job is no longer available.')

    return render(
        request,
        'jobs/job_detail.html',
        {
            'job': job,
            'has_applied': has_applied
        }
    )
