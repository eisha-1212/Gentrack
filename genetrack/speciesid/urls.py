from django.urls import path
from . import views

urlpatterns = [
    path("species_identify/", views.species_identification, name="species_identification"),
    path("species_identify/download/", views.download_report, name="download_report"),
]
