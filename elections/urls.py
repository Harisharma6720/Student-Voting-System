from django.urls import path

from elections import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.admin_home, name='dashboard'),

    # Booths
    path('booths/', views.booth_list, name='booth_list'),
    path('booths/create/', views.booth_create, name='booth_create'),
    path('booths/<int:booth_id>/toggle/', views.booth_toggle, name='booth_toggle'),
    path('booths/<int:booth_id>/regenerate/', views.booth_regenerate, name='booth_regenerate'),
    path('booths/<int:booth_id>/delete/', views.booth_delete, name='booth_delete'),

    # Election Commissioner
    path('commissioner/', views.commissioner_view, name='commissioner_view'),
    path('commissioner/create/', views.commissioner_create, name='commissioner_create'),
    path('commissioner/regenerate/', views.commissioner_regenerate, name='commissioner_regenerate'),

    # Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:category_id>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:category_id>/delete/', views.category_delete, name='category_delete'),

    # Students
    path('students/', views.student_list, name='student_list'),
    path('students/create/', views.student_create, name='student_create'),
    path('students/<int:student_id>/edit/', views.student_edit, name='student_edit'),
    path('students/<int:student_id>/delete/', views.student_delete, name='student_delete'),
    path('students/import/', views.student_import, name='student_import'),

    # Candidates
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('candidates/create/', views.candidate_create, name='candidate_create'),
    path('candidates/<int:candidate_id>/edit/', views.candidate_edit, name='candidate_edit'),
    path('candidates/<int:candidate_id>/delete/', views.candidate_delete, name='candidate_delete'),
]
