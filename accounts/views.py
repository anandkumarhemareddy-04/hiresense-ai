
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST

from .forms import (
    CandidateRegistrationForm,
    RecruiterRegistrationForm
)


def home(request):

    return render(request, 'home.html')


def candidate_register(request):

    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':

        form = CandidateRegistrationForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Candidate account created successfully!'
            )

            return redirect('login')

    else:

        form = CandidateRegistrationForm()

    return render(
        request,
        'accounts/candidate_register.html',
        {'form': form}
    )


def recruiter_register(request):

    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':

        form = RecruiterRegistrationForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Recruiter account created successfully!'
            )

            return redirect('login')

    else:

        form = RecruiterRegistrationForm()

    return render(
        request,
        'accounts/recruiter_register.html',
        {'form': form}
    )


def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            messages.success(
                request,
                f'Welcome, {user.first_name or user.username}!'
            )

            return redirect('dashboard_redirect')

    else:

        form = AuthenticationForm(request)

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


@login_required
def dashboard_redirect(request):

    if request.user.is_staff:
        return redirect('admin:index')

    elif request.user.role == 'candidate':
        return redirect('candidate_dashboard')

    elif request.user.role == 'recruiter':
        return redirect('recruiter_dashboard')

    else:
        raise PermissionDenied(
            "Invalid user role."
        )


@require_POST
@login_required
def logout_view(request):

    logout(request)

    messages.success(
        request,
        'You have been logged out successfully.'
    )

    return redirect('home')
