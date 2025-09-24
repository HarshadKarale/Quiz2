from django.urls import path
from . import views

urlpatterns = [
    path('summary/', views.analytics_summary, name='analytics-summary'),
    path('charts/', views.analytics_charts, name='analytics-charts'),
]
