from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.user_logout, name='logout'),
    path('apply-leave/', views.apply_leave, name='apply_leave'),
    path('my-leaves/', views.my_leaves, name='my_leaves'),
    path('admin-leaves/', views.admin_leaves, name='admin_leaves'),
path(
    'admin-leave/<int:leave_id>/',
    views.update_leave_status,
    name='update_leave_status'
),
path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
path('change-password/', views.change_password, name='change_password'),
path(
    'forgot-password/',
    views.forgot_password,
    name='forgot_password'
),
]