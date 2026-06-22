from django.urls import path

from voting import views_commissioner as views

app_name = 'commissioner'

urlpatterns = [
    path('', views.panel, name='panel'),
    path('active.json', views.active_json, name='active_json'),
    path('revoke/<int:session_id>/', views.revoke, name='revoke'),
]