
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction

from accounts.decorators import role_required
from applications.models import Application
from .models import CandidateProfile
from .forms import CandidateProfileForm
from .services import resume_response


@role_required('candidate')
def dashboard(request):

    applications = Application.objects.filter(
        candidate__user=request.user
    )

    profile = CandidateProfile.objects.filter(
        user=request.user
    ).first()

    context = {
        'profile': profile,

        'total_applications': applications.count(),

        'shortlisted': applications.filter(
            status=Application.Status.SHORTLISTED
        ).count(),

        'interviews': applications.filter(
            status=Application.Status.INTERVIEW
        ).count(),

        'selected': applications.filter(
            status=Application.Status.SELECTED
        ).count(),

        'recent_applications': applications.select_related(
            'job'
        )[:5]
    }

    return render(
        request,
        'candidates/dashboard.html',
        context
    )


@role_required('candidate')
def profile_view(request):

    profile = CandidateProfile.objects.filter(
        user=request.user
    ).first()

    if profile is None:
        profile = CandidateProfile(user=request.user)

    old_resume = profile.resume.name

    if request.method == 'POST':

        form = CandidateProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():

            with transaction.atomic():

                candidate = form.save(commit=False)

                candidate.user = request.user

                candidate.save()

                if old_resume and old_resume != candidate.resume.name:

                    storage = candidate.resume.storage

                    transaction.on_commit(
                        lambda: storage.delete(old_resume),
                        robust=True
                    )

            messages.success(
                request,
                'Candidate profile updated successfully!'
            )

            return redirect('candidate_profile')

    else:

        form = CandidateProfileForm(instance=profile)

    return render(
        request,
        'candidates/profile.html',
        {'form': form, 'profile': profile}
    )


@role_required('candidate')
def download_resume(request):

    profile = get_object_or_404(
        CandidateProfile,
        user=request.user
    )

    return resume_response(profile)
