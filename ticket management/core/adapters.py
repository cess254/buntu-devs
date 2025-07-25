from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

class MySocialAccountAdapter(DefaultSocialAccountAdapter):
    def is_open_for_signup(self, request, sociallogin):
        # Allow signup immediately
        return True

    def pre_social_login(self, request, sociallogin):
        # Called just after login, before the user is logged in.
        pass

    def get_connect_redirect_url(self, request, socialaccount):
        # Where to redirect after connecting social account
        return '/admin/dashboard/'  # Your dashboard URL

    def get_login_redirect_url(self, request):
        # Where to redirect after login
        return '/admin/dashboard/'  # Your dashboard URL

    def is_auto_signup_allowed(self, request, sociallogin):
        # Automatically sign up users without confirmation page
        return True
