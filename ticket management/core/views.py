from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone # Import timezone
from django.template.loader import render_to_string # Import render_to_string
from django.urls import reverse # Import reverse
from .models import SystemSetting, User, Ticket, Comment, Client # Import SystemSetting, User, Ticket, Comment, and Client model
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str


def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = None
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            pass # User does not exist, will be handled by authenticate returning None

        system_settings = SystemSetting.objects.first() # Re-fetch system settings here to ensure it's available for this logic

        if user: # Only apply lockout/inactive checks if user exists
            if system_settings and system_settings.user_status_management_enabled:
                # Check if the account is locked
                if user.is_locked():
                    messages.error(request, 'Your account is locked due to too many failed login attempts. Please try again later.')
                    return redirect('login')

                # Check for inactive employee accounts
                if user.role == 'employee' and user.status == 'inactive':
                    messages.error(request, 'Your account is inactive. Please contact the administrator.')
                    return redirect('login')

        # Authenticate the user
        authenticated_user = authenticate(request, email=email, password=password)

        if authenticated_user is not None:
            # Successful login: reset failed attempts and lockout
            authenticated_user.failed_login_attempts = 0
            authenticated_user.lockout_until = None
            authenticated_user.status = 'active' # Ensure status is active on successful login
            authenticated_user.save()
            login(request, authenticated_user)
            if authenticated_user.role == 'admin':
                return redirect('adminportal:dashboard')
            elif authenticated_user.role == 'employee':
                return redirect('employeeportal:employee_dashboard')
            else:
                messages.error(request, 'Invalid role assigned.')
        else:
            # Failed login: increment attempts only if user exists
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

    return render(request, 'login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, '✅ You have been logged out successfully.')
    return redirect(reverse('core:login'))


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.hashers import make_password
from .models import User, Comment  # make sure this is your custom User model
from django.http import JsonResponse

from .models import User, Client # make sure this is your custom User model and import Client

def signup_client(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        phone = request.POST.get('phone') # Get phone number
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('signup_client')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('signup_client')

        system_settings = SystemSetting.objects.first()
        default_role = system_settings.new_user_default_role if system_settings else 'client'

        user = User.objects.create(
            email=email,
            username=username,
            role=default_role, # Use the default role from SystemSetting
            password=make_password(password),
        )
        
        # Create a Client object only if the default role is 'client'
        if default_role == 'client':
            Client.objects.create(
                name=username, # Using username as client name
                email=email,
                phone=phone,
            )

        login(request, user)
        messages.success(request, "Account created successfully!")
        return redirect('login')

    return render(request, 'signup_client.html')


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

    # Get all comments for the ticket, ordered by the Comment model's Meta class
    # The Comment model's Meta class should handle ordering (pinned first, then by creation date)
    comments = Comment.objects.filter(ticket=comment.ticket).prefetch_related('bookmarked_by', 'likes')
    
    # Get system settings for rendering comment items
    system_settings = SystemSetting.objects.first()

    # Render each comment item individually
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
def get_all_comments_for_ticket(request, comment_id): # comment_id is not strictly needed but kept for URL consistency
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

def activate_client_account(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        # Activate the user account
        user.status = 'active'
        user.save()

        # Also activate the associated client profile
        try:
            client = Client.objects.get(user=user)
            client.status = 'active'
            client.save()
        except Client.DoesNotExist:
            # Handle case where a user might not have a client profile (e.g., admin/employee)
            # or if the client profile was somehow deleted.
            pass

        messages.success(request, 'Your account has been successfully activated. You can now log in.')
        return redirect('login')
    else:
        messages.error(request, 'The activation link is invalid or has expired.')
        return redirect('login')

def activate_employee_account(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        # Activate the user account
        user.status = 'active'
        user.save()
        messages.success(request, 'Your employee account has been successfully activated. You can now log in.')
        return redirect('login')
    else:
        messages.error(request, 'The activation link is invalid or has expired.')
        return redirect('login')
