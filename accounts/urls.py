from django.urls import path

from accounts import views

app_name = 'accounts'

urlpatterns = [
    path('', views.role_select, name='role_select'),
    path('login/admin/', views.admin_login, name='admin_login'),
    path('login/commissioner/', views.commissioner_login, name='commissioner_login'),
    path('login/booth/', views.booth_login, name='booth_login'),
    path('logout/', views.logout_view, name='logout'),
]
