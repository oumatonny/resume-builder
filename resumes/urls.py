from django.urls import path
from . import views

urlpatterns = [
    path('', views.LandingView.as_view(), name='landing'),
    path("resumes/", views.DashboardView.as_view(), name="dashboard"),
    path("create/", views.UploadView.as_view(), name="upload"),
    path("signup/", views.SignUpView.as_view(), name="signup"),
    path("enhance/<int:pk>/", views.EnhanceView.as_view(), name="enhance"),
    path("preview/<int:pk>/", views.PreviewView.as_view(), name="preview"),
    path("download/docx/<int:pk>/", views.DownloadDocxView.as_view(), name="download_docx"),
    path("download/pdf/<int:pk>/", views.DownloadPDFView.as_view(), name="download_pdf"),
    path("download/cover/docx/<int:pk>/", views.DownloadCoverDocxView.as_view(), name="download_cover_docx"),
]