from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='borrowing/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', views.register_view, name='register'),

    # REST API Endpoints for Tkinter Desktop App
    path('api/inventory/', views.api_inventory, name='api_inventory'),
    path('api/inventory/add/', views.api_add_inventory, name='api_add_inventory'),
    path('api/inventory/<int:item_id>/delete/', views.api_delete_inventory, name='api_delete_inventory'),
    path('api/requests/', views.api_requests, name='api_requests'),
    path('api/requests/<int:record_id>/status/', views.api_update_status, name='api_update_status'),
]