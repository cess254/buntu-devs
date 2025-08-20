from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from core.models import Ticket, Client, Comment, SystemSetting # Import SystemSetting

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
        is_public = request.POST.get('is_public') == 'on' # Get is_public from frontend
        if content:
            comment = Comment(
                ticket=ticket,
                content=content,
                is_public=is_public # Save the public/private status
            )
            if request.user.is_authenticated:
                comment.user = request.user
            comment.save()
            messages.success(request, 'Comment added successfully.')
            return redirect('employeeportal:ticket_detail_page', pk=ticket.id)
    
    system_settings = SystemSetting.objects.get_or_create(pk=1)[0] # Get the single instance of SystemSetting
    
    # Employees can see all comments (public and private)
    comments = ticket.comments.all().order_by('created_at')

    context = {
        'ticket': ticket,
        'comments': comments, # Pass comments to the template
        'system_settings': system_settings, # Pass system settings to context
    }
    return render(request, 'employeeportal/ticket_detail.html', context)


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
        deadline = request.POST.get('deadline')
        admin_id = request.POST.get('admin')

        internal_client, created = Client.objects.get_or_create(name="Internal Employee")
        admin_user = None
        if admin_id:
            from core.models import User
            try:
                # Assuming 'admin' in the context of assigning a ticket means assigning to a technician (employee)
                technician_user = User.objects.get(id=admin_id, role='employee')
            except User.DoesNotExist:
                technician_user = None

        new_ticket = Ticket.objects.create(
            title=title,
            description=description,
            priority=priority,
            deadline=deadline,
            creator=request.user,
            client=internal_client,
            technician=technician_user if technician_user else None,
        )

        # Create notification for the assigned technician (if any)
        if new_ticket.technician:
            Notification.objects.create(
                user=new_ticket.technician,
                content=f"You have been assigned a new ticket: {new_ticket.title}",
                url=reverse('employeeportal:ticket_detail_page', args=[new_ticket.id]),
                target_id=new_ticket.id,
                target_type='ticket'
            )
        
        # Create notification for the ticket creator
        Notification.objects.create(
            user=new_ticket.creator,
            content=f"You created a new ticket: {new_ticket.title}",
            url=reverse('employeeportal:ticket_detail_page', args=[new_ticket.id]),
            target_id=new_ticket.id,
            target_type='ticket'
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

        # ✅ Only send email if technician enabled notifications
        technician = request.user
        if technician.email_notifications_enabled and technician.notify_on_completion:
            try:
                send_mail(
                    subject=f"Confirmation: Ticket #{ticket.id} Completed",
                    message=f"You have successfully completed Ticket #{ticket.id} - '{ticket.title}'.\n\n"
                            f"Issue: {issue_description}\n"
                            f"Solution: {solution}\n\n"
                            f"Thank you for your effort!",
                    from_email='manzonjogu91@gmail.com',
                    recipient_list=[technician.email],
                    fail_silently=False,
                )
            except Exception as e:
                print("Email send failed:", e)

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
            user.username = request.POST.get("username")
            user.email = request.POST.get("email")
            user.save()
            messages.success(request, "✅ Profile updated successfully.")

        elif "update_notifications" in request.POST:
            user.email_notifications_enabled = bool(request.POST.get("enable_email"))
            user.notify_on_assignment = bool(request.POST.get("notify_assignment"))
            user.notify_on_completion = bool(request.POST.get("notify_completion"))
            user.save()
            messages.success(request, "✅ Email preferences updated.")


    return render(request, "employeeportal/profile.html", {
        "user": user,
        "tickets": tickets,
        "status_filter": status_filter,
        "password_form": password_form
    })



#settings view
from django.contrib.auth.decorators import login_required

@login_required
def settings_view(request):
    if request.method == 'POST':
        # This part needs to be adapted based on which form is submitted.
        # For now, assuming only email settings are handled via POST in this view.
        # If other forms are introduced in partials, their POST handling will need to be added here.
        user = request.user
        user.email_notifications_enabled = 'enable_email' in request.POST
        user.notify_on_assignment = 'notify_assignment' in request.POST if user.email_notifications_enabled else False
        user.notify_on_completion = 'notify_completion' in request.POST if user.email_notifications_enabled else False
        user.save()
        messages.success(request, "✅ Email notification settings updated.")
        # Redirect to the settings page, the active tab will be handled by JS
        return redirect('employeeportal:settings')

    return render(request, 'employeeportal/settings.html', {
        'user': request.user,
    })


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
