from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/candidate/',views.candidate_register,name='candidate_register'),
    path('register/recruiter/',views.recruiter_register,name='recruiter_register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('dashboard/',views.dashboard_redirect,name='dashboard_redirect'),
]