from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.adapter import DefaultAccountAdapter
from django.urls import reverse
from allauth.account.utils import user_pk_to_url_str
from django.contrib.auth.tokens import default_token_generator

class MySocialAccountAdapter(DefaultSocialAccountAdapter):
    def is_open_for_signup(self, request, sociallogin):
        return True

    def pre_social_login(self, request, sociallogin):
        pass

    def get_connect_redirect_url(self, request, socialaccount):
        return '/admin/dashboard/'

    def get_login_redirect_url(self, request):
        return '/admin/dashboard/'

    def is_auto_signup_allowed(self, request, sociallogin):
        return True


class CustomAccountAdapter(DefaultAccountAdapter):
    def get_email_context(self, request, email_address, signup):
        context = super().get_email_context(request, email_address, signup)
        user = email_address.user

        # Always generate reset password URL, even if user has a password
        uid = user_pk_to_url_str(user)
        key = default_token_generator.make_token(user)
        password_reset_url = reverse(
            'account_reset_password_from_key',
            kwargs={'uidb36': uid, 'key': key}
        )
        context['password_reset_url'] = request.build_absolute_uri(password_reset_url)

        return context
