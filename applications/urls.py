from django.urls import path
from . import views


urlpatterns = [

    path(
        'apply/<int:pk>/',
        views.apply_job,
        name='apply_job'
    ),

    path(
        'my/',
        views.my_applications,
        name='my_applications'
    ),

    path(
        'job/<int:pk>/applicants/',
        views.job_applicants,
        name='job_applicants'
    ),

    path(
        '<int:pk>/status/',
        views.update_status,
        name='update_status'
    ),

    path(
        '<int:pk>/resume/',
        views.applicant_resume,
        name='applicant_resume'
    ),

]