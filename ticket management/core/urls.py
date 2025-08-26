from django.urls import path
from . import views
from django.contrib.auth import views as auth_views # Import Django's built-in auth views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('accounts/login/', views.user_login, name='account_login'),  # Add Django's default admin login URL
    path('logout/', views.user_logout, name='logout'),
    path('signup/', views.signup_client, name='signup_client'),
    path('comment/<int:comment_id>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
    path('comment/<int:comment_id>/pin/', views.toggle_pin, name='toggle_pin'),
    path('comment/<int:comment_id>/like/', views.toggle_like, name='toggle_like'),
    path('comment/<int:comment_id>/get_all_for_ticket/', views.get_all_comments_for_ticket, name='get_all_comments_for_ticket'), # New URL for fetching all comments

    path('activate/client/<uidb64>/<token>/', views.activate_client_account, name='activate_client_account'),
    path('activate/employee/<uidb64>/<token>/', views.activate_employee_account, name='activate_employee_account'),
    
]
