from django.urls import path
from . import views
from . import v2_views
from allauth.account.views import (
    PasswordResetFromKeyView,
    PasswordResetFromKeyDoneView,
)

urlpatterns = [
    path("", v2_views.frontend_root_redirect, name="home"),
    path("login/", v2_views.login_selector, name="login"),
    path("login/frontend/", v2_views.frontend_login_redirect, name="frontend_login"),
    path("login/backend/", views.user_login, name="backend_login"),
    path("accounts/login/", v2_views.login_selector, name="account_login"),
    path("legacy/login/", views.user_login, name="legacy_login"),
    path("logout/", views.user_logout, name="logout"),
    path("signup/", views.signup_client, name="signup_client"),
    path(
        "activate/client/<uidb64>/<token>/",
        views.activate_client_account,
        name="activate_client_account",
    ),
    path(
        "activate/employee/<uidb64>/<token>/",
        views.activate_employee_account,
        name="activate_employee_account",
    ),

    path(
        "comment/<int:comment_id>/bookmark/",
        v2_views.legacy_mutation_disabled,
        name="toggle_bookmark",
    ),
    path(
        "comment/<int:comment_id>/pin/",
        v2_views.legacy_mutation_disabled,
        name="toggle_pin",
    ),
    path(
        "comment/<int:comment_id>/like/",
        v2_views.legacy_mutation_disabled,
        name="toggle_like",
    ),
    path(
        "comment/<int:comment_id>/get_all_for_ticket/",
        views.get_all_comments_for_ticket,
        name="get_all_comments_for_ticket",
    ),

    # 🔑 Password reset/change for both new users & forgot password flow
    path(
        "accounts/password/reset/key/<uidb36>/<key>/",
        PasswordResetFromKeyView.as_view(template_name="account/password_reset_from_key.html"),
        name="account_reset_password_from_key",
    ),
    path(
        "accounts/password/reset/key/done/",
        PasswordResetFromKeyDoneView.as_view(template_name="account/password_reset_from_key_done.html"),
        name="account_reset_password_from_key_done",
    ),
]
