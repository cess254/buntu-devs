from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.http import HttpResponseRedirect
from .models import SystemSetting, User, Ticket, Comment, Client
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from allauth.account.views import PasswordResetView, PasswordResetFromKeyView, PasswordResetFromKeyDoneView
from allauth.account.forms import ResetPasswordForm
from allauth.socialaccount.models import SocialApp



class CustomPasswordResetView(PasswordResetView):
    template_name = 'account/password_reset.html'
    form_class = ResetPasswordForm

    def form_valid(self, form):
        form.save(self.request)
        messages.success(self.request, "A password reset link has been sent to your email. Please check your inbox.")
        return self.render_to_response(self.get_context_data(form=form))

def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me') == 'on'

        user = None
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            pass

        system_settings = SystemSetting.objects.first()

        if user:
            if system_settings and system_settings.user_status_management_enabled:
                if user.is_locked():
                    messages.error(request, 'Your account is locked due to too many failed login attempts. Please try again later.')
                    return redirect('core:backend_login')

                if user.role == 'employee' and user.status == 'inactive':
                    messages.error(request, 'Your account is inactive. Please contact the administrator.')
                    return redirect('core:backend_login')

        authenticated_user = authenticate(request, email=email, password=password)

        if authenticated_user is not None:
            authenticated_user.failed_login_attempts = 0
            authenticated_user.lockout_until = None
            authenticated_user.status = 'active'
            authenticated_user.save()
            login(request, authenticated_user)
            if remember_me:
                request.session.set_expiry(60 * 60 * 24 * 14)  # 14 days
            else:
                request.session.set_expiry(0)  # Browser session only
            if authenticated_user.role == 'admin':
                return redirect('adminportal:dashboard')
            elif authenticated_user.role == 'employee':
                return redirect('employeeportal:employee_dashboard')
            else:
                messages.error(request, 'Invalid role assigned.')
        else:
            if user:
                user.failed_login_attempts += 1
                system_settings = SystemSetting.objects.first()
                max_attempts = system_settings.account_lockout_attempts if system_settings else 5
                lockout_duration_minutes = system_settings.account_lockout_duration_minutes if system_settings else 15

                if user.failed_login_attempts >= max_attempts:
                    user.status = 'locked'
                    user.lockout_until = timezone.now() + timezone.timedelta(minutes=lockout_duration_minutes)
                    messages.error(request, f'Your account has been locked for {lockout_duration_minutes} minutes due to too many failed login attempts.')
                else:
                    messages.error(request, 'Invalid email or password.')
                user.save()
            else:
                messages.error(request, 'Invalid email or password.')

    google_login_enabled = SocialApp.objects.filter(provider='google').exists()
    return render(request, 'login.html', {'google_login_enabled': google_login_enabled})


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect(reverse('core:login'))


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from .models import User, Comment
from django.http import JsonResponse
from allauth.account.utils import send_email_confirmation
from allauth.account.models import EmailAddress

from .models import User, Client

def signup_client(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        phone = request.POST.get('phone')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('core:signup_client')

        system_settings = SystemSetting.objects.first()
        default_role = system_settings.new_user_default_role if system_settings else 'client'

        user = User.objects.create(
            email=email,
            username=username,
            role=default_role,
        )
        user.is_active = False
        user.save()
        
        if default_role == 'client':
            Client.objects.create(
                user=user,
                name=username,
                email=email,
                phone=phone,
            )
        
        send_email_confirmation(request, user, signup=True)
        messages.success(request, "Account created successfully! Please check your email for a verification link to set your password and activate your account.")
        return redirect('core:login')

    google_login_enabled = SocialApp.objects.filter(provider='google').exists()
    return render(request, 'signup_client.html', {'google_login_enabled': google_login_enabled})


@login_required
def toggle_bookmark(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    user = request.user

    if user in comment.bookmarked_by.all():
        comment.bookmarked_by.remove(user)
        bookmarked = False
    else:
        comment.bookmarked_by.add(user)
        bookmarked = True

    return JsonResponse({'bookmarked': bookmarked})


@login_required
def toggle_pin(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    
    if request.user.role != 'admin':
        return JsonResponse({'error': 'You do not have permission to perform this action.'}, status=403)

    comment.is_pinned = not comment.is_pinned
    comment.save()

    comments = Comment.objects.filter(ticket=comment.ticket).prefetch_related('bookmarked_by', 'likes')
    
    system_settings = SystemSetting.objects.first()

    updated_comment_items_html = []
    for c in comments:
        updated_comment_items_html.append(render_to_string(
            'partials/comment_item.html',
            {'comment': c, 'system_settings': system_settings, 'request': request},
            request=request
        ))

    return JsonResponse({'is_pinned': comment.is_pinned, 'updated_comment_items_html': updated_comment_items_html})


@login_required
def toggle_like(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    user = request.user

    if user in comment.likes.all():
        comment.likes.remove(user)
        liked = False
    else:
        comment.likes.add(user)
        liked = True

    return JsonResponse({'liked': liked, 'likes_count': comment.likes.count()})


@login_required
def get_all_comments_for_ticket(request, comment_id):
    ticket_id = request.GET.get('ticket_id')
    if not ticket_id:
        return JsonResponse({'error': 'Ticket ID is required.'}, status=400)

    try:
        ticket = Ticket.objects.get(id=ticket_id)
    except Ticket.DoesNotExist:
        return JsonResponse({'error': 'Ticket not found.'}, status=404)

    comments = Comment.objects.filter(ticket=ticket).prefetch_related('bookmarked_by', 'likes')
    system_settings = SystemSetting.objects.first()

    updated_comment_items_html = []
    for c in comments:
        updated_comment_items_html.append(render_to_string(
            'partials/comment_item.html',
            {'comment': c, 'system_settings': system_settings, 'request': request},
            request=request
        ))
    
    return JsonResponse({'updated_comment_items_html': updated_comment_items_html})


def _activate_account(request, uidb64, token, expected_role):
    try:
        user_id = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=user_id)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        if expected_role and user.role != expected_role:
            messages.error(request, "This activation link does not match the account type.")
            return redirect('core:login')

        user.status = 'active'
        user.is_active = True
        user.failed_login_attempts = 0
        user.lockout_until = None
        user.save(update_fields=['status', 'is_active', 'failed_login_attempts', 'lockout_until'])
        messages.success(request, "Your account has been reactivated. You can now log in.")
    else:
        messages.error(request, "Activation link is invalid or has expired.")

    return redirect('core:login')


def activate_client_account(request, uidb64, token):
    return _activate_account(request, uidb64, token, expected_role='client')


def activate_employee_account(request, uidb64, token):
    return _activate_account(request, uidb64, token, expected_role='employee')
