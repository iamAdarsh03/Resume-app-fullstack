from django.urls import path
from .views import (
    ResumeParsingStatsView,
    ResumeUploadView,
    ResumeListView,
    ResumeDetailView,
    ResumeFileDownloadView
)

urlpatterns = [
    path('upload/', ResumeUploadView.as_view(), name='resume-upload'),
    path("stats/", ResumeParsingStatsView.as_view()),
    path('resumes/', ResumeListView.as_view(), name='resume-list'),
    path('resumes/<int:pk>/', ResumeDetailView.as_view(), name='resume-detail'),
    path('resumes/<int:pk>/download/', ResumeFileDownloadView.as_view(), name='resume-download'),

]
