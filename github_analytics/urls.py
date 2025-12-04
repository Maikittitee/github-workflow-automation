# github_analytics/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('analyze', views.analyze_pull_requests, name='analyze_prs'),
    path('assign-reviewers', views.assign_reviewers, name='assign_reviewers'),
    path('stats', views.get_stats, name='get_stats'),
]