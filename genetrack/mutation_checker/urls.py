from django.urls import path
from . import views

app_name = "mutation_checker"

urlpatterns = [
    path("", views.mutation_dashboard_view, name="dashboard"),
    path("mutation/<str:species>/", views.mutation_view, name="mutation"),
    path("download/<str:species>/", views.download_report, name="download_report"),
]
