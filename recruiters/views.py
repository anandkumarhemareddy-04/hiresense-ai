from django.shortcuts import render
from accounts.decorators import role_required


@role_required('recruiter')
def dashboard(request):

    return render(
        request,
        'recruiters/dashboard.html'
    )