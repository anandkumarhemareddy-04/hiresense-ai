
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from accounts.decorators import role_required
from jobs.models import Job
from applications.models import Application

from .models import Company, RecruiterProfile
from .forms import CompanyForm, RecruiterProfileForm


@role_required('recruiter')
def dashboard(request):

    jobs = Job.objects.filter(
        recruiter__user=request.user
    )

    applications = Application.objects.filter(
        job__recruiter__user=request.user
    )

    profile = RecruiterProfile.objects.filter(
        user=request.user
    ).select_related('company').first()

    context = {
        'profile': profile,

        'total_jobs': jobs.count(),

        'active_jobs': jobs.filter(
            is_active=True,
            deadline__gte=timezone.localdate()
        ).count(),

        'total_applicants': applications.count(),

        'shortlisted': applications.filter(
            status=Application.Status.SHORTLISTED
        ).count(),

        'recent_applications': applications.select_related(
            'candidate__user',
            'job'
        )[:5]
    }

    return render(
        request,
        'recruiters/dashboard.html',
        context
    )


@role_required('recruiter')
def profile_view(request):

    company = Company.objects.filter(
        owner=request.user
    ).first()

    profile = RecruiterProfile.objects.filter(
        user=request.user
    ).first()

    if company is None:
        company = Company(owner=request.user)

    if profile is None:
        profile = RecruiterProfile(user=request.user)

    if request.method == 'POST':

        company_form = CompanyForm(
            request.POST,
            instance=company,
            prefix='company'
        )

        recruiter_form = RecruiterProfileForm(
            request.POST,
            instance=profile,
            prefix='recruiter'
        )

        company_valid = company_form.is_valid()
        recruiter_valid = recruiter_form.is_valid()

        if company_valid and recruiter_valid:

            with transaction.atomic():

                company = company_form.save(commit=False)

                company.owner = request.user

                company.save()

                recruiter = recruiter_form.save(commit=False)

                recruiter.user = request.user

                recruiter.company = company

                recruiter.save()

            messages.success(
                request,
                'Company and recruiter profile updated successfully!'
            )

            return redirect('recruiter_profile')

    else:

        company_form = CompanyForm(
            instance=company,
            prefix='company'
        )

        recruiter_form = RecruiterProfileForm(
            instance=profile,
            prefix='recruiter'
        )

    return render(
        request,
        'recruiters/profile.html',
        {
            'company_form': company_form,
            'recruiter_form': recruiter_form
        }
    )
