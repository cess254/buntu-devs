from django.urls import path
from . import views
from allauth.account.views import (
    PasswordResetFromKeyView,
    PasswordResetFromKeyDoneView,
)

urlpatterns = [
    path("login/", views.user_login, name="login"),
    path("accounts/login/", views.user_login, name="account_login"),
    path("logout/", views.user_logout, name="logout"),
    path("signup/", views.signup_client, name="signup_client"),

    path(
        "comment/<int:comment_id>/bookmark/",
        views.toggle_bookmark,
        name="toggle_bookmark",
    ),
    path(
        "comment/<int:comment_id>/pin/",
        views.toggle_pin,
        name="toggle_pin",
    ),
    path(
        "comment/<int:comment_id>/like/",
        views.toggle_like,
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
