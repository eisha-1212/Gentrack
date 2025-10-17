from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('forgot_password/', views.forgot_password_view, name='forgot_password'),
    path('dashboard/', views.dashboard_view, name='dashboard'),  # your dashboard page
    path('dna-match/', views.dna_match_view, name='dna_match'),
    path("download-pdf/", views.download_pdf, name="download_pdf"),
]
