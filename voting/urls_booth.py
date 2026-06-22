from django.urls import path

from voting import views_booth as views

app_name = 'booth'

urlpatterns = [
    path('', views.entry, name='entry'),
    path('vote/<int:session_id>/', views.vote, name='vote'),
    path('done/<int:session_id>/', views.done, name='done'),
]