from django.urls import path
from . import views


urlpatterns = [

    path(
        'dashboard/',
        views.dashboard,
        name='recruiter_dashboard'
    ),

    path(
        'profile/',
        views.profile_view,
        name='recruiter_profile'
    ),

]