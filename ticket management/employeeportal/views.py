from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from core.models import Ticket, Client, Comment, SystemSetting, User # Import SystemSetting and User
from django.http import HttpResponse, JsonResponse # Added JsonResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
import io
from django.conf import settings
import os
from django.urls import reverse # Import reverse
from core.utils.notification_utils import send_global_notification # Moved to top
import re # Added for mention parsing
from django.views.decorators.http import require_POST # Added require_POST
import json # Added json for parsing request body

#employee dashboard
@login_required
def employee_dashboard(request):
    completed_tickets = Ticket.objects.filter(technician=request.user, status='completed').count()
    pending_tickets = Ticket.objects.filter(technician=request.user, status='pending').count()
    high_priority = Ticket.objects.filter(technician=request.user, priority='high').count()
    from core.models import User
    admins = User.objects.filter(role='admin')

    return render(request, 'employeeportal/employee_dashboard.html', {
        'completed_count': completed_tickets,
        'pending_count': pending_tickets,
        'high_priority_count': high_priority,
        'admins': admins,
    })


#employee ticket handler
@login_required
def employee_tickets(request):
    user = request.user
    filter_option = request.GET.get('filter', '')
    status = request.GET.get('status', '')
    search_query = request.GET.get('search', '')

    # Base queryset - all tickets assigned to the user
    tickets = Ticket.objects.filter(technician=user)

    if search_query:
        tickets = tickets.filter(title__icontains=search_query)

    # Apply filters
    if filter_option == 'high_priority':
        tickets = tickets.filter(priority='high')
    elif filter_option == 'my_tickets':
        # Already filtered by technician=user, so no additional filter needed
        pass
    elif filter_option == 'overdue':
        from django.utils import timezone
        tickets = tickets.filter(deadline__lt=timezone.now().date(), status__in=['pending', 'in_progress'])
    elif status:
        if status == 'pending_approval':
            tickets = tickets.filter(status='pending_approval')
        else:
            tickets = tickets.filter(status=status)

    # Apply default sorting preference from user settings
    default_sorting = user.default_ticket_sorting
    if default_sorting == 'newest':
        tickets = tickets.order_by('-created_at')
    elif default_sorting == 'oldest':
        tickets = tickets.order_by('created_at')
    elif default_sorting == 'priority_high':
        # Assuming 'priority' field has a defined order (e.g., 'urgent', 'high', 'medium', 'low')
        # You might need a custom ordering if the string values don't sort as expected
        from django.db.models import Case, When
        tickets = tickets.order_by(
            Case(
                When(priority='urgent', then=0),
                When(priority='high', then=1),
                When(priority='medium', then=2),
                When(priority='low', then=3),
                default=4
            )
        )
    elif default_sorting == 'priority_low':
        from django.db.models import Case, When
        tickets = tickets.order_by(
            Case(
                When(priority='low', then=0),
                When(priority='medium', then=1),
                When(priority='high', then=2),
                When(priority='urgent', then=3),
                default=4
            )
        )
    else:
        # Fallback to default if no preference or unrecognized preference
        tickets = tickets.order_by('status', '-created_at')

    per_page = request.GET.get('per_page', 10) # Default to 10 entries per page
    try:
        per_page = int(per_page)
    except ValueError:
        per_page = 10 # Fallback to default if not a valid integer

    paginator = Paginator(tickets, per_page)
    page = request.GET.get('page', 1)

    try:
        paginated_tickets = paginator.page(page)
    except PageNotAnInteger:
        paginated_tickets = paginator.page(1)
    except EmptyPage:
        paginated_tickets = paginator.page(paginator.num_pages)

    clients = Client.objects.all()
    from core.models import User
    from django.utils import timezone # Import timezone
    admins = User.objects.filter(role='admin')

    return render(request, 'employeeportal/tickets.html', {
        'tickets': paginated_tickets,
        'clients': clients,
        'status': status,
        'filter_option': filter_option,
        'search_query': search_query,
        'per_page': per_page,
        'total_tickets': tickets.count(),
        'admins': admins,
        'now': timezone.now(), # Pass current time to template
    })



#ticket defination
@login_required
def ticket_detail_page(request, pk):
    # Removed technician=request.user filter to allow any logged-in employee to view the ticket
    ticket = get_object_or_404(Ticket, pk=pk)
    
    if request.method == 'POST':
        # Handle saving issue description, solution, and sign-off attachment
        if 'solution' in request.POST and 'issue_description' in request.POST:
            if ticket.status == 'pending': # Only allow editing if status is pending
                ticket.solution = request.POST.get('solution')
                ticket.issue_description = request.POST.get('issue_description')
                
                signoff_file = request.FILES.get('signoff_attachment')
                if signoff_file:
                    ticket.signoff_attachment = signoff_file.name # Basic file handling
                
                ticket.save()
                messages.success(request, 'Ticket details updated successfully.')
                return redirect('employeeportal:ticket_detail_page', pk=ticket.id)
            else:
                messages.error(request, 'Ticket details cannot be edited in the current status.')
        
        # Handle comments (existing logic)
        content = request.POST.get('content')
        # Get is_public from frontend, if not provided, use user's default preference
        is_public_from_form = request.POST.get('is_public')
        if is_public_from_form is not None:
            is_public = is_public_from_form == 'on'
        else:
            is_public = request.user.default_comment_visibility == 'public' # Use user's default

        if content:
            parent_comment_id = request.POST.get('parent_comment_id')
            parent_comment = None
            if parent_comment_id:
                try:
                    parent_comment = Comment.objects.get(pk=parent_comment_id)
                except Comment.DoesNotExist:
                    pass # Invalid parent_comment_id, proceed without it

            comment = Comment(
                ticket=ticket,
                content=content,
                is_public=is_public, # Save the public/private status
                parent_comment=parent_comment # Assign parent comment
            )
            if request.user.is_authenticated:
                comment.user = request.user
            comment.save()
            messages.success(request, 'Comment added successfully.')
            
            # Send notification for new comment (to the creator of the comment)
            # This notification is for the comment author, confirming their comment was added.
            send_global_notification(
                recipient_users=[request.user],
                subject=f"New Comment on Ticket #{ticket.id}: {ticket.title}",
                content=f"Your comment has been added to ticket '{ticket.title}': {content[:100]}...",
                url=f"/employee/tickets/{ticket.id}/",
                ticket=ticket,
                notification_type='new_comment'
            )

            # Notify ticket creator if they are not the comment author and have notifications enabled
            if ticket.creator and ticket.creator != request.user and ticket.creator.email_new_comment:
                send_global_notification(
                    recipient_users=[ticket.creator],
                    subject=f"New Comment on Your Ticket #{ticket.id}",
                    content=f"'{comment.user.username}' added a new comment to your ticket '{ticket.title}': {content[:100]}...",
                    url=f"/employee/tickets/{ticket.id}/",
                    ticket=ticket,
                    notification_type='new_comment'
                )

            # Notify assigned technician if they are not the comment author/creator and have notifications enabled
            if ticket.technician and ticket.technician != request.user and ticket.technician != ticket.creator and ticket.technician.email_new_comment:
                send_global_notification(
                    recipient_users=[ticket.technician],
                    subject=f"New Comment on Ticket #{ticket.id} (Assigned to You)",
                    content=f"'{comment.user.username}' added a new comment to ticket '{ticket.title}' assigned to you: {content[:100]}...",
                    url=f"/employee/tickets/{ticket.id}/",
                    ticket=ticket,
                    notification_type='new_comment'
                )

            # Logic for comment replies
            if parent_comment and parent_comment.user and parent_comment.user.notify_on_comment_reply:
                # Ensure the replier is not notifying themselves if they are the parent comment user
                if parent_comment.user != request.user:
                    send_global_notification(
                        recipient_users=[parent_comment.user],
                        subject=f"New Reply to your Comment on Ticket #{ticket.id}",
                        content=f"'{comment.user.username}' replied to your comment on ticket '{ticket.title}': {content[:100]}...",
                        url=f"/employee/tickets/{ticket.id}/",
                        ticket=ticket,
                        notification_type='comment_reply'
                    )

            # Logic for mentions
            mentioned_usernames = re.findall(r'@(\w+)', content)
            for username in mentioned_usernames:
                try:
                    mentioned_user = User.objects.get(username=username)
                    # Ensure the mentioned user is not the current user and has mention notifications enabled
                    if mentioned_user != request.user and mentioned_user.notify_on_mention:
                        send_global_notification(
                            recipient_users=[mentioned_user],
                            subject=f"You were mentioned in a comment on Ticket #{ticket.id}",
                            content=f"'{comment.user.username}' mentioned you in a comment on ticket '{ticket.title}': {content[:100]}...",
                            url=f"/employee/tickets/{ticket.id}/",
                            ticket=ticket,
                            notification_type='mention'
                        )
                except User.DoesNotExist:
                    pass # Mentioned user not found, do nothing

            return redirect('employeeportal:ticket_detail_page', pk=ticket.id)
    
    system_settings = SystemSetting.objects.get_or_create(pk=1)[0] # Get the single instance of SystemSetting
    
    # Employees can see all comments (public and private)
    comments = ticket.comments.all().order_by('created_at')

    # Determine default_comment_visibility for the current user
    default_comment_visibility = request.user.default_comment_visibility if request.user.is_authenticated else 'public'

    context = {
        'ticket': ticket,
        'comments': comments, # Pass comments to the template
        'system_settings': system_settings, # Pass system settings to context
        'default_comment_visibility': default_comment_visibility, # Pass default comment visibility
        'current_user_role': request.user.role, # Pass current user role for conditional display
    }
    return render(request, 'employeeportal/ticket_detail.html', context)


# New views for comment actions (like, bookmark, pin)
@require_POST
@login_required
def toggle_like_comment(request, pk):
    try:
        comment = Comment.objects.get(pk=pk)
        user = request.user
        if user in comment.likes.all():
            comment.likes.remove(user)
            message = "Comment unliked."
            is_liked = False
        else:
            comment.likes.add(user)
            message = "Comment liked."
            is_liked = True
        return JsonResponse({'success': True, 'message': message, 'is_liked': is_liked, 'likes_count': comment.likes.count()})
    except Comment.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@require_POST
@login_required
def toggle_bookmark_comment(request, pk):
    try:
        comment = Comment.objects.get(pk=pk)
        user = request.user
        if user in comment.bookmarked_by.all():
            comment.bookmarked_by.remove(user)
            message = "Comment unbookmarked."
            is_bookmarked = False
        else:
            comment.bookmarked_by.add(user)
            message = "Comment bookmarked."
            is_bookmarked = True
        return JsonResponse({'success': True, 'message': message, 'is_bookmarked': is_bookmarked})
    except Comment.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@require_POST
@login_required
def pin_comment(request, pk):
    try:
        comment = Comment.objects.get(pk=pk)
        # Only allow pinning if the user is an admin or has specific permission
        # For employee portal, we might restrict this or allow based on system settings
        # Assuming for now, any logged-in employee can pin if system setting allows
        system_settings = SystemSetting.objects.first()
        if not system_settings or not system_settings.enable_comments_pin:
            return JsonResponse({'success': False, 'message': 'Pinning comments is disabled.'}, status=403)

        comment.is_pinned = True
        comment.save()
        return JsonResponse({'success': True, 'message': 'Comment pinned successfully.', 'is_pinned': True})
    except Comment.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@require_POST
@login_required
def unpin_comment(request, pk):
    try:
        comment = Comment.objects.get(pk=pk)
        system_settings = SystemSetting.objects.first()
        if not system_settings or not system_settings.enable_comments_pin:
            return JsonResponse({'success': False, 'message': 'Pinning comments is disabled.'}, status=403)

        comment.is_pinned = False
        comment.save()
        return JsonResponse({'success': True, 'message': 'Comment unpinned successfully.', 'is_pinned': False})
    except Comment.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

#clients dashboard views
from core.models import Client


#clients dashboard views
from core.models import Client
@login_required
def employee_clients(request):
    clients_list = Client.objects.all().order_by('name') # Order by name for consistent pagination

    per_page = request.GET.get('per_page', 10) # Default to 10 entries per page
    try:
        per_page = int(per_page)
    except ValueError:
        per_page = 10 # Fallback to default if not a valid integer

    paginator = Paginator(clients_list, per_page)
    page = request.GET.get('page', 1)

    try:
        clients = paginator.page(page)
    except PageNotAnInteger:
        clients = paginator.page(1)
    except EmptyPage:
        clients = paginator.page(paginator.num_pages)

    return render(request, 'employeeportal/clients.html', {
        'clients': clients,
        'per_page': per_page,
        'total_clients': clients_list.count(),
    })


#employee create ticket
from django.contrib import messages
from core.models import Ticket, Client

@login_required
def employee_create_ticket(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        priority = request.POST.get('priority')
        if not priority: # If no priority was selected in the form
            priority = request.user.default_ticket_priority # Use the user's default preference
        deadline = request.POST.get('deadline')
        admin_id = request.POST.get('admin')

        internal_client, created = Client.objects.get_or_create(name="Internal Employee")
        
        # Determine the technician for the new ticket
        technician_to_assign = None
        if admin_id: # If a specific admin was selected in the form
            try:
                technician_to_assign = User.objects.get(id=admin_id, role='admin')
            except User.DoesNotExist:
                pass # Admin not found, proceed without assigning
        elif request.user.default_ticket_admin: # Use user's default if no specific admin was selected
            technician_to_assign = request.user.default_ticket_admin

        new_ticket = Ticket.objects.create(
            title=title,
            description=description,
            priority=priority,
            deadline=deadline,
            creator=request.user,
            client=internal_client,
            technician=technician_to_assign,
        )

        # Create notification for the assigned technician (if any)
        if new_ticket.technician:
            from core.utils.notification_utils import send_global_notification
            send_global_notification(
                recipient_users=[new_ticket.technician],
                subject=f"New Ticket Assigned: {new_ticket.title}",
                content=f"You have been assigned a new ticket: {new_ticket.title}",
                url=f"/employee/tickets/{new_ticket.id}/",
                ticket=new_ticket,
                notification_type='new_ticket_assigned'
            )
        
        # Create notification for the ticket creator
        from core.utils.notification_utils import send_global_notification
        send_global_notification(
            recipient_users=[new_ticket.creator],
            subject=f"Ticket Created: {new_ticket.title}",
            content=f"You created a new ticket: {new_ticket.title}",
            url=f"/employee/tickets/{new_ticket.id}/",
            ticket=new_ticket,
            notification_type='new_ticket_created_employee'
        )

        messages.success(request, "✅ Ticket created successfully.")
        return redirect('employeeportal:employee_tickets')

    return render(request, 'employeeportal/employee_create_ticket.html')


#django json view details ticket
from django.http import JsonResponse

@login_required
def ticket_detail_json(request, pk):
    ticket = Ticket.objects.get(pk=pk, technician=request.user)
    data = {
        'id': ticket.id,
        'title': ticket.title,
        'description': ticket.description,
        'priority': ticket.priority,
        'status': ticket.status,
        'created_at': ticket.created_at.strftime('%Y-%m-%d'),
        'client': ticket.client.name,
        'issue_description': ticket.issue_description or '', # Always include
        'solution': ticket.solution or '', # Always include
        'signoff_attachment': ticket.signoff_attachment or '', # Always include
    }
    return JsonResponse(data)



from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from core.models import Ticket

@csrf_exempt
@login_required
def complete_ticket(request):
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_id')
        issue_description = request.POST.get('issue_description')
        solution = request.POST.get('solution')
        signoff_file = request.FILES.get('signoff_attachment')

        if not issue_description or not solution:
            return JsonResponse({'error': '⚠️ Issue and solution are required.'}, status=400)

        try:
            ticket = Ticket.objects.get(pk=ticket_id, technician=request.user)
        except Ticket.DoesNotExist:
            return JsonResponse({'error': 'Ticket not found or unauthorized.'}, status=404)

        # Update ticket
        ticket.issue_description = issue_description
        ticket.solution = solution
        ticket.status = 'pending_approval'
        if signoff_file:
            ticket.signoff_attachment = signoff_file.name  # You can improve file handling later
        ticket.save()

        # Send notification if technician enabled granular notifications for completion
        technician = request.user
        from core.utils.notification_utils import send_global_notification
        send_global_notification(
            recipient_users=[technician],
            subject=f"Confirmation: Ticket #{ticket.id} Completed",
            content=f"You have successfully completed Ticket #{ticket.id} - '{ticket.title}'."
                    f"Solution: {solution}\n\n"
                    f"Thank you for your effort!",
            url=f"/employee/tickets/{ticket.id}/",
            ticket=ticket,
            notification_type='ticket_status_change' # Reusing this type for completion
        )

        messages.success(request, '✅ Ticket has been completed pending approval.')
        return redirect('employeeportal:ticket_detail_page', pk=ticket.id)

#profile
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from core.models import Ticket

@login_required
def profile_view(request):
    user = request.user
    tickets = Ticket.objects.filter(creator=user).order_by('-created_at')
    status_filter = request.GET.get('status')

    if status_filter:
        tickets = tickets.filter(status=status_filter)

    password_form = PasswordChangeForm(user=user)

    if request.method == "POST":
        if "change_password" in request.POST:
            password_form = PasswordChangeForm(user=user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, password_form.user)
                messages.success(request, "✅ Password changed successfully.")
            else:
                messages.error(request, "⚠️ Please correct the password error below.")

        elif "update_profile" in request.POST:
            full_name = request.POST.get('full_name', '').strip()
            name_parts = full_name.split(' ', 1)
            user.first_name = name_parts[0] if name_parts else ''
            user.last_name = name_parts[1] if len(name_parts) > 1 else ''
            user.email = request.POST.get("email")
            user.save()
            messages.success(request, "✅ Profile updated successfully.")

        elif "update_notifications" in request.POST:
            user.email_notifications_enabled = bool(request.POST.get("enable_email"))
            user.notify_on_assignment = bool(request.POST.get("notify_assignment"))
            user.notify_on_completion = bool(request.POST.get("notify_completion"))
            user.save()
            messages.success(request, "✅ Email preferences updated.")


    from django.utils import timezone # Import timezone
    system_settings = SystemSetting.objects.first()
    date_format = system_settings.date_format if system_settings else "M d, Y" # Default if no settings
    system_timezone = system_settings.timezone if system_settings else "UTC" # Default if no settings
    return render(request, "employeeportal/profile.html", {
        "user": user,
        "tickets": tickets,
        "status_filter": status_filter,
        "password_form": password_form,
        "now": timezone.now(), # Pass current time to template
        "date_format": date_format,
        "system_timezone": system_timezone,
    })



#settings view
from django.contrib.auth.decorators import login_required

from core.models import SystemSetting, User # Ensure User is imported if not already

@login_required
def settings_view(request):
    # Always fetch the user object directly from the database to ensure it's fresh
    user = User.objects.get(pk=request.user.pk)
    system_settings = SystemSetting.objects.first() # Assuming a single SystemSetting instance

    if request.method == 'POST':
        # Handle Account & Security settings
        if 'save_profile' in request.POST:
            full_name = request.POST.get('inputName', '').strip()
            name_parts = full_name.split(' ', 1)
            user.first_name = name_parts[0] if name_parts else ''
            user.last_name = name_parts[1] if len(name_parts) > 1 else ''
            user.email = request.POST.get('inputEmail')
            user.phone_number = request.POST.get('inputPhone')
            user.two_factor_enabled = 'flexSwitch2FA' in request.POST
            user.save()
            messages.success(request, "✅ Account & Security settings updated successfully.")
            return redirect(reverse('employeeportal:settings') + '?tab=account-security')

        if 'change_password' in request.POST:
            # Pass the freshly fetched user object to the form
            password_form = PasswordChangeForm(user=user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, password_form.user)
                # Removed redundant user.save() as password_form.save() handles it
                messages.success(request, "✅ Password changed successfully.")
            else:
                print("PasswordChangeForm errors:", password_form.errors) # Debugging: print form errors to console
                print("Request user password hash:", request.user.password) # Debugging: print request.user's password hash
                print("Form user password hash (from DB):", user.password) # Debugging: print the user object's password hash passed to the form
                print("Submitted old_password:", request.POST.get('old_password')) # Debugging: print the submitted old password
                messages.error(request, "⚠️ Please correct the password error below.")
            return redirect(reverse('employeeportal:settings') + '?tab=account-security')

        if 'save_notifications' in request.POST:
            user.email_notifications_enabled = 'emailNotificationsToggle' in request.POST
            
            # Granular Email Notification Settings
            if user.email_notifications_enabled:
                user.email_new_ticket_assigned = 'newTicketAssignedEmail' in request.POST
                user.email_ticket_status_change = 'ticketStatusChangeEmail' in request.POST
                user.email_new_comment = 'newCommentEmail' in request.POST
            else:
                user.email_new_ticket_assigned = False
                user.email_ticket_status_change = False
                user.email_new_comment = False

            user.notify_on_assignment = True # This seems to be a general setting, not tied to granular email
            user.notify_on_completion = True # This seems to be a general setting, not tied to granular email
            user.notify_on_new_comment = True # This seems to be a general setting, not tied to granular email
            user.in_app_notifications_enabled = 'inAppNotificationsToggle' in request.POST
            user.desktop_new_ticket_assigned = 'newTicketAssignedDesktop' in request.POST
            user.desktop_ticket_status_change = 'ticketStatusChangeDesktop' in request.POST
            user.desktop_new_comment = 'newCommentDesktop' in request.POST
            user.default_comment_visibility = request.POST.get('defaultCommentVisibility')
            user.notify_on_comment_reply = 'notifyOnCommentReply' in request.POST
            user.notify_on_mention = 'notifyOnMention' in request.POST
            user.save()
            messages.success(request, "✅ Notification & Communication settings updated.")
            return redirect(reverse('employeeportal:settings') + '?tab=notifications-communication')

        if 'save_ticket_preferences' in request.POST:
            user.default_ticket_view = request.POST.get('defaultTicketView')
            user.default_ticket_sorting = request.POST.get('defaultTicketSorting')
            user.default_ticket_priority = request.POST.get('defaultTicketPriority')
            
            default_admin_id = request.POST.get('defaultTicketAdmin')
            if default_admin_id:
                try:
                    user.default_ticket_admin = User.objects.get(id=default_admin_id, role='admin')
                except User.DoesNotExist:
                    user.default_ticket_admin = None # Admin not found, set to None
            else:
                user.default_ticket_admin = None # No admin selected

            user.sla_reminder_threshold = request.POST.get('slaReminderThreshold')
            user.save()
            messages.success(request, "✅ Ticket Management Preferences updated.")
            return redirect(reverse('employeeportal:settings') + '?tab=ticket-management')

        if 'save_personalization' in request.POST:
            user.theme_preference = request.POST.get('theme_preference')
            user.accent_color = request.POST.get('accentColor') # This name is consistent
            user.language_preference = request.POST.get('languageSelect') # This name is consistent
            user.timezone_preference = request.POST.get('timeZoneSelect') # This name is consistent
            user.date_format_preference = request.POST.get('dateFormat') # This name is consistent
            user.save()
            messages.success(request, "✅ Personalization & Display settings updated.")
            return redirect(reverse('employeeportal:settings') + '?tab=personalization-display')
        
        # If no specific form type was matched, it's an invalid submission
        messages.error(request, "Invalid form submission.")
        return redirect(reverse('employeeportal:settings'))

    admins = User.objects.filter(role='admin') # Fetch all admin users
    context = {
        'user': user,
        'system_settings': system_settings,
        'admins': admins, # Pass admins to the template
        # Pass current values for forms in partials
        # Account & Security
        'phone_number': user.phone_number,
        'two_factor_enabled': user.two_factor_enabled,

        # Notifications & Communication
        'email_notifications_enabled': user.email_notifications_enabled,
        'email_new_ticket_assigned': user.email_new_ticket_assigned,
        'email_ticket_status_change': user.email_ticket_status_change,
        'email_new_comment': user.email_new_comment,
        'notify_on_assignment': user.notify_on_assignment,
        'notify_on_new_comment': user.notify_on_new_comment,
        'in_app_notifications_enabled': user.in_app_notifications_enabled,
        'desktop_new_ticket_assigned': user.desktop_new_ticket_assigned,
        'desktop_ticket_status_change': user.desktop_ticket_status_change,
        'desktop_new_comment': user.desktop_new_comment,
        'default_comment_visibility': user.default_comment_visibility,
        'notify_on_comment_reply': user.notify_on_comment_reply,
        'notify_on_mention': user.notify_on_mention,

        # Ticket Management Preferences
        'default_ticket_view': user.default_ticket_view,
        'default_ticket_sorting': user.default_ticket_sorting,
        'default_ticket_priority': user.default_ticket_priority,
        'default_ticket_admin': user.default_ticket_admin.id if user.default_ticket_admin else None, # Export admin ID
        'sla_reminder_threshold': user.sla_reminder_threshold,

        # Personalization & Display Preferences
        'theme_preference': user.theme_preference,
        'accent_color': user.accent_color,
        'language_preference': user.language_preference,
        'timezone_preference': user.timezone_preference,
        'date_format_preference': user.date_format_preference,
    }
    return render(request, 'employeeportal/settings.html', context)

@login_required
def export_data_pdf(request):
    user = request.user
    
    # Fetch user-related data
    user_data = {
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'phone_number': user.phone_number,
        'date_joined': user.date_joined,
        'last_login': user.last_login,
        'email_notifications_enabled': user.email_notifications_enabled,
        'email_new_ticket_assigned': user.email_new_ticket_assigned,
        'email_ticket_status_change': user.email_ticket_status_change,
        'email_new_comment': user.email_new_comment,
        'in_app_notifications_enabled': user.in_app_notifications_enabled,
        'desktop_new_ticket_assigned': user.desktop_new_ticket_assigned,
        'desktop_ticket_status_change': user.desktop_ticket_status_change,
        'desktop_new_comment': user.desktop_new_comment,
        'default_comment_visibility': user.default_comment_visibility,
        'notify_on_comment_reply': user.notify_on_comment_reply,
        'notify_on_mention': user.notify_on_mention,
        'default_ticket_view': user.default_ticket_view,
        'default_ticket_sorting': user.default_ticket_sorting,
        'default_ticket_priority': user.default_ticket_priority,
        'sla_reminder_threshold': user.sla_reminder_threshold,
        'theme_preference': user.theme_preference,
        'accent_color': user.accent_color,
        'language_preference': user.language_preference,
        'timezone_preference': user.timezone_preference,
        'date_format_preference': user.date_format_preference,
    }

    # Fetch tickets created by the user
    tickets_created = Ticket.objects.filter(creator=user).order_by('-created_at')
    tickets_assigned = Ticket.objects.filter(technician=user).order_by('-created_at')
    
    # Fetch comments made by the user
    comments_made = Comment.objects.filter(user=user).order_by('-created_at')

    context = {
        'user_data': user_data,
        'tickets_created': tickets_created,
        'tickets_assigned': tickets_assigned,
        'comments_made': comments_made,
    }

    template_path = 'employeeportal/data_export_pdf.html'
    template = get_template(template_path)
    html = template.render(context)

    # Create a PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{user.username}_data_export.pdf"'

    # Find the static files directory
    static_root = settings.STATIC_ROOT if settings.STATIC_ROOT else os.path.join(settings.BASE_DIR, 'staticfiles')

    # Function to retrieve static files for xhtml2pdf
    def link_callback(uri, rel):
        # use short variable names
        sUrl = settings.STATIC_URL      # Typically /static/
        sRoot = static_root             # Typically /path/to/static/
        mUrl = settings.MEDIA_URL       # Typically /media/
        mRoot = settings.MEDIA_ROOT     # Typically /path/to/media/

        # convert URIs to absolute system paths
        if uri.startswith(mUrl):
            path = os.path.join(mRoot, uri.replace(mUrl, ""))
        elif uri.startswith(sUrl):
            path = os.path.join(sRoot, uri.replace(sUrl, ""))
        else:
            return uri  # handle absolute uri
        
        # make sure that file exists
        if not os.path.isfile(path):
                raise Exception(
                    'media URI must start with %s or %s' % (sUrl, mUrl)
                )
        return path

    pisa_status = pisa.CreatePDF(
        html, dest=response,
        link_callback=link_callback
    )
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response


#notifications and messages views
from django.contrib import messages
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from core.models import Notification, Message

@login_required
def notifications_view(request):
    notifications = request.user.notifications.order_by('-created_at')
    unread_notification_count = notifications.filter(is_read=False).count()
    
    # Optionally mark them as read
    notifications.update(is_read=True)

    return render(request, 'employeeportal/notifications.html', {
        'notifications': notifications,
        'unread_notification_count': unread_notification_count, # Pass unread notification count for client-side display
    })

@login_required
def messages_view(request):
    filter_option = request.GET.get('filter', 'all') # Default to 'all'

    received_messages = request.user.received_messages.order_by('-created_at')
    sent_messages = request.user.sent_messages.order_by('-created_at')

    unread_message_count = received_messages.filter(is_read=False).count()

    if filter_option == 'unread':
        messages_to_display = received_messages.filter(is_read=False)
    elif filter_option == 'sent':
        messages_to_display = sent_messages
    else: # 'all'
        messages_to_display = received_messages

    # Mark received messages as read only when viewing 'all' or 'unread' received messages
    # and only if they are actually received messages (not sent messages)
    if filter_option in ['all', 'unread']:
        received_messages.filter(is_read=False).update(is_read=True)

    from core.models import User
    admins = User.objects.filter(role='admin')

    return render(request, 'employeeportal/messages.html', {
        'messages': messages_to_display, # This will be the filtered list for the main display
        'sent_messages': sent_messages, # Pass sent messages separately for the 'Sent' tab
        'admins': admins,
        'filter_option': filter_option, # Pass the filter option to the template for active tab styling
        'unread_message_count': unread_message_count, # Pass unread message count for client-side display
    })

@login_required
def compose_message(request):
    if request.method == 'POST':
        recipient_id = request.POST.get('receiver')
        content = request.POST.get('content')

        try:
            recipient = User.objects.get(id=recipient_id, role='admin')
            Message.objects.create(
                sender=request.user,
                recipient=recipient,
                content=content
            )
            messages.success(request, "✅ Message sent successfully.")
        except User.DoesNotExist:
            messages.error(request, "⚠️ Selected recipient is not a valid admin.")
        except Exception as e:
            messages.error(request, f"⚠️ Error sending message: {e}")
        
        return redirect('employeeportal:employee_messages')
    
    # This view is primarily for POST requests from the modal.
    # If accessed directly via GET, redirect to messages list.
    return redirect('employeeportal:employee_messages')


# views.py

@login_required
def email_notification_settings(request):
    user = request.user

    if request.method == 'POST':
        enable_all = 'enable_email' in request.POST
        notify_assignment = 'notify_assignment' in request.POST
        notify_completion = 'notify_completion' in request.POST

        user.email_notifications_enabled = enable_all
        user.notify_on_assignment = notify_assignment if enable_all else False
        user.notify_on_completion = notify_completion if enable_all else False
        user.save()

        messages.success(request, "✅ Notification preferences updated.")

    return render(request, 'partials/email.html')  # or wherever your form lives


from django.db.models import Q
from core.models import Ticket, Client, User, Notification # Import User and Notification models
from django.http import JsonResponse
from django.views.decorators.http import require_POST

@login_required
def global_search_results(request):
    query = request.GET.get('q')
    results = {
        'tickets': [],
        'clients': [],
        'employees': []
    }

    if query:
        # Search tickets
        tickets = Ticket.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(client__name__icontains=query) |
            Q(technician__username__icontains=query)
        ).distinct()
        results['tickets'] = tickets

        # Search clients
        clients = Client.objects.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query)
        ).distinct()
        results['clients'] = clients

        # Search employees (users with role 'employee')
        employees = User.objects.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query),
            role='employee'
        ).distinct()
        results['employees'] = employees

    return render(request, 'employeeportal/global_search_results.html', {
        'query': query,
        'results': results
    })

@require_POST
@login_required
def mark_notification_read(request, pk):
    try:
        notification = Notification.objects.get(pk=pk, user=request.user)
        notification.is_read = True
        notification.save()
        return JsonResponse({'status': 'success'})
    except Notification.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Notification not found or unauthorized'}, status=404)

@require_POST
@login_required
def mark_all_notifications_read(request):
    request.user.notifications.update(is_read=True)
    messages.success(request, "✅ All notifications marked as read.")
    return JsonResponse({'status': 'success', 'message': 'All notifications marked as read.'})

@require_POST
@login_required
def delete_all_notifications(request):
    request.user.notifications.all().delete()
    messages.success(request, "✅ All notifications deleted.")
    return JsonResponse({'status': 'success', 'message': 'All notifications deleted.'})

@require_POST
@login_required
def mark_all_messages_read(request):
    request.user.received_messages.update(is_read=True)
    messages.success(request, "✅ All messages marked as read.")
    return JsonResponse({'status': 'success', 'message': 'All messages marked as read.'})

@require_POST
@login_required
def delete_all_messages(request):
    request.user.received_messages.all().delete()
    messages.success(request, "✅ All messages deleted.")
    return JsonResponse({'status': 'success', 'message': 'All messages deleted.'})

@require_POST
@login_required
def delete_message(request, pk):
    try:
        message = Message.objects.get(pk=pk, recipient=request.user)
        message.delete()
        messages.success(request, "✅ Message deleted successfully.")
        return JsonResponse({'status': 'success'})
    except Message.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Message not found or unauthorized'}, status=404)

@login_required
def deactivate_account(request):
    if request.method == 'POST':
        user = request.user
        user.is_active = False
        user.save()

        # Notify all active administrators
        admins = User.objects.filter(role='admin', is_active=True)
        for admin in admins:
            Notification.objects.create(
                user=admin,
                content=f"Employee {user.get_full_name() or user.username} has deactivated their account.",
                target_id=user.id,
                target_type='user_deactivation'
            )

        logout(request)
        messages.info(request, "Your account has been deactivated.")
        return redirect(reverse('login') + '?deactivated=true')
    return redirect('employeeportal:settings')
