from django.urls import path

from dashboard import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.live, name='live'),
    path('data.json', views.data_json, name='data_json'),
]
