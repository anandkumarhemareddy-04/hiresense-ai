from django.urls import path
from . import views


urlpatterns = [

    path(
        'dashboard/',
        views.dashboard,
        name='candidate_dashboard'
    ),

    path(
        'profile/',
        views.profile_view,
        name='candidate_profile'
    ),

    path(
        'resume/',
        views.download_resume,
        name='candidate_resume'
    ),

]