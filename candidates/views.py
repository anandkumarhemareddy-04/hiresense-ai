from django.shortcuts import render
from accounts.decorators import role_required


@role_required('candidate')
def dashboard(request):

    return render(
        request,
        'candidates/dashboard.html'
    )