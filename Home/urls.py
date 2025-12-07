from django.urls import path
from . import views

# Urls to the views
urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/create/', views.create_event, name='create_event'),
    path('admin-dashboard/edit/<int:pk>/', views.update_event, name='update_event'),
    path('admin-dashboard/delete/<int:pk>/', views.delete_event, name='delete_event'),
]