from django.urls import path
from . import views

urlpatterns = [
    path('download-pdf/', views.download_pdf, name='download_pdf'),
    path("", views.index, name="buscar_sentencias"), 
    path("descargar/", views.download_csv, name="download_csv"),
]
