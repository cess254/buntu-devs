from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from core.models import Ticket, Client, User, Notification, SystemSetting, TicketConfigurationProfile, Comment
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Count, Q, Avg, DurationField, ExpressionWrapper, F, Case, When, Value, IntegerField, CharField
from django.db.models.functions import ExtractMonth # Import ExtractMonth
from datetime import datetime
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponse
from django.utils import timezone
from django.core.files.storage import default_storage
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.hashers import make_password
import secrets
import string
import json
from django.template.loader import render_to_string # For rendering email templates
from django.core.mail import EmailMessage # For sending HTML emails
from django.contrib.auth.tokens import default_token_generator # For password reset token
from django.utils.encoding import force_bytes # For encoding user ID
from django.utils.http import urlsafe_base64_encode # For encoding user ID
from django.urls import reverse # For generating URLs
from django.conf import settings # For accessing SITE_URL or similar setting
import csv # For CSV reports
from io import BytesIO # For PDF reports
from xhtml2pdf import pisa # For PDF reports

from django.urls import reverse_lazy


def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@user_passes_test(is_admin)
@login_required
def admin_dashboard(request):
    system_settings = SystemSetting.objects.first()
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()

    total_tickets = Ticket.objects.count()
    completed_tickets = Ticket.objects.filter(status='completed').count()
    pending_tickets = Ticket.objects.filter(status='pending').count()
    high_priority_tickets = Ticket.objects.filter(priority='high').count()

    top_clients = Client.objects.annotate(ticket_count=Count('ticket')).order_by('-ticket_count')[:3]
    
    technician_workload = User.objects.filter(role='employee').annotate(
        ticket_count=Count('assigned_tickets')
    ).order_by('-ticket_count')

    recent_activity = Ticket.objects.order_by('-created_at')[:5]

    context = {
        'total_tickets': total_tickets,
        'completed_tickets': completed_tickets,
        'pending_tickets': pending_tickets,
        'high_priority_tickets': high_priority_tickets,
        'top_clients': top_clients,
        'technician_workload': technician_workload,
        'recent_activity': recent_activity,
        'system_settings': system_settings, # Pass system settings
        'active_ticket_profile': active_ticket_profile, # Pass active ticket profile
    }
    return render(request, 'adminportal/dashboard.html', context)

@user_passes_test(is_admin)
def clients_view(request):
    query = request.GET.get('q', '')
    per_page = int(request.GET.get('per_page', 10)) # Get per_page from request, default to 10
    highlight_id = request.GET.get('highlight_id')
    highlight_type = request.GET.get('highlight_type')

    clients_list = Client.objects.annotate(ticket_count=Count('ticket')).order_by('-created_at')

    if query:
        clients_list = clients_list.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query)
        )
    
    paginator = Paginator(clients_list, per_page)
    page = request.GET.get('page', 1)

    # If highlight_id is present, calculate the correct page
    if highlight_id and highlight_type == 'client':
        try:
            target_client = Client.objects.get(id=highlight_id)
            # Find the index of the target client in the filtered and ordered list
            # This requires fetching all IDs, which can be inefficient for very large datasets
            # A more efficient way would be to use database-specific window functions or
            # estimate the page based on ordering. For now, this approach is simpler.
            all_client_ids = list(clients_list.values_list('id', flat=True))
            if target_client.id in all_client_ids:
                target_index = all_client_ids.index(target_client.id)
                target_page_number = (target_index // per_page) + 1
                page = str(target_page_number)
            else:
                # If client not found in the current filtered list, clear highlight
                highlight_id = None
                highlight_type = None
        except Client.DoesNotExist:
            highlight_id = None
            highlight_type = None
        except Exception as e:
            # Log the error for debugging
            print(f"Error calculating page for highlight_id: {e}")
            highlight_id = None
            highlight_type = None

    try:
        clients = paginator.page(page)
    except PageNotAnInteger:
        clients = paginator.page(1)
    except EmptyPage:
        clients = paginator.page(paginator.num_pages)

    total_clients = Client.objects.count()
    total_tickets = Ticket.objects.count()
    avg_tickets_per_client = total_tickets / total_clients if total_clients > 0 else 0

    context = {
        'clients': clients,
        'total_clients': total_clients,
        'total_tickets': total_tickets,
        'avg_tickets_per_client': round(avg_tickets_per_client, 1),
        'search_query': query,
        'per_page': per_page,
        'highlight_id': highlight_id, # Pass highlight_id to template
        'highlight_type': highlight_type, # Pass highlight_type to template
    }
    return render(request, 'adminportal/clients.html', context)

@user_passes_test(is_admin)
def toggle_client_status(request, client_id):
    if request.method == 'POST':
        system_settings = SystemSetting.objects.first()
        if not (system_settings and system_settings.user_status_management_enabled):
            messages.error(request, 'User status management is currently disabled in system settings.')
            return redirect('adminportal:clients') # Redirect here if disabled

        client = get_object_or_404(Client, id=client_id)
        new_status = request.POST.get('status')
        if new_status in ['active', 'inactive']:
            client.status = new_status.lower()
            client.save()
            messages.success(request, f'Client status updated to {client.status.capitalize()}.')

            if new_status == 'inactive':
                if client.user: # Check if client has an associated user
                    # Generate activation link
                    uid = urlsafe_base64_encode(force_bytes(client.user.pk))
                    token = default_token_generator.make_token(client.user)
                    activation_path = reverse('core:activate_client_account', kwargs={'uidb64': uid, 'token': token})
                    activation_url = f"{request.scheme}://{request.get_host()}{activation_path}"

                    email_subject = "Your Account Has Been Deactivated"
                    email_html_content = render_to_string('emails/client_deactivated.html', {
                        'client_name': client.name,
                        'activation_url': activation_url,
                        'system_settings': system_settings,
                    })

                    if system_settings and system_settings.default_from_email:
                        try:
                            from django.core.mail import get_connection # Import get_connection here
                            connection_params = {
                                'host': system_settings.smtp_host,
                                'port': system_settings.smtp_port,
                                'use_tls': system_settings.smtp_use_tls,
                                'use_ssl': system_settings.smtp_use_ssl,
                            }
                            if system_settings.smtp_username and system_settings.smtp_password:
                                connection_params['username'] = system_settings.smtp_username
                                connection_params['password'] = system_settings.smtp_password

                            connection = get_connection(**connection_params, fail_silently=False)

                            email_message = EmailMessage(
                                email_subject,
                                email_html_content,
                                system_settings.default_from_email,
                                [client.email],
                                connection=connection
                            )
                            email_message.content_subtype = "html"
                            email_message.send(fail_silently=False)
                            messages.info(request, f"Deactivation email sent to {client.email}.")
                        except Exception as e:
                            messages.error(request, f"Failed to send deactivation email: {e}")
                    else:
                        messages.warning(request, "Deactivation email not sent: Default From Email is not configured.")
                else:
                    messages.warning(request, "Client does not have an associated user account. Deactivation email not sent.")
        else:
            messages.error(request, 'Invalid status provided.')
        return redirect('adminportal:clients') # Always redirect after POST
    return redirect('adminportal:clients') # Redirect for GET requests or if not POST

@user_passes_test(is_admin)
def add_client_page(request):
    return render(request, 'adminportal/add_client.html')

@user_passes_test(is_admin)
@require_POST
def handle_add_client_submission(request):
    name = request.POST.get('name')
    email = request.POST.get('email')
    phone = request.POST.get('phone')

    if not (name and email and phone):
        messages.error(request, "Please fill in all required fields (Name, Email, Phone).")
        return redirect('adminportal:add_client') # Redirect back to the form page

    if User.objects.filter(email=email).exists():
        messages.error(request, "A user with this email already exists.")
        return redirect('adminportal:add_client') # Redirect back to the form page

    # Generate a random password for the new client
    characters = string.ascii_letters + string.digits + string.punctuation
    default_password = ''.join(secrets.choice(characters) for i in range(12)) # 12-character random password

    system_settings = SystemSetting.objects.first()
    initial_status = 'active'
    if system_settings and system_settings.user_status_management_enabled:
        # If status management is enabled, new users are active by default, but could be changed later.
        # For now, we'll keep it active as there's no setting for default new user status other than role.
        pass 

    # Create the User object for the client
    user = User.objects.create(
        email=email,
        username=name, # Using client name as username
        role='client',
        password=make_password(default_password),
        status=initial_status, # Set initial status based on setting
    )
    user.save()

    # Create the Client object and link it to the User
    client_obj = Client.objects.create(user=user, name=name, email=email, phone=phone, status=initial_status) # Set initial status for client
    
    # Construct the URL for the client's page with a highlight parameter
    client_url = reverse('adminportal:clients') + f'?highlight_id={client_obj.id}&highlight_type=client'

    # Create a notification for the new client creation
    Notification.objects.create(
        user=request.user, # The admin who created the client
        content=f"New Client Created: {name}",
        url=client_url,
        target_id=client_obj.id, # Use client_obj.id here
        target_type='client'
    )

    # Generate password reset link
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_password_path = reverse('account_reset_password_from_key', kwargs={'uidb36': uid, 'key': token})
    reset_password_url = f"{request.scheme}://{request.get_host()}{reset_password_path}"

    email_subject = "Welcome to Our Service - Your New Account Details"
    email_html_content = render_to_string('emails/client_welcome.html', {
        'client_name': name,
        'client_email': email,
        'default_password': default_password,
        'reset_password_url': reset_password_url,
    })

    # Send email only if send_new_user_welcome_email is enabled
    if system_settings and system_settings.send_new_user_welcome_email:
        try:
            # Create an explicit connection using SystemSetting values
            connection_params = {
                'host': system_settings.smtp_host,
                'port': system_settings.smtp_port,
                'use_tls': system_settings.smtp_use_tls,
                'use_ssl': system_settings.smtp_use_ssl,
            }
            if system_settings.smtp_username and system_settings.smtp_password:
                connection_params['username'] = system_settings.smtp_username
                connection_params['password'] = system_settings.smtp_password

            connection = get_connection(**connection_params, fail_silently=False)

            email_message = EmailMessage(
                email_subject,
                email_html_content,
                system_settings.default_from_email, # Use default_from_email from SystemSetting
                [email],
                connection=connection # Pass the explicit connection
            )
            email_message.content_subtype = "html" # Main content is now HTML
            email_message.send(fail_silently=False)
            messages.success(request, f"Client '{name}' was successfully added. An email with login details has been sent to {email}.")
        except Exception as e:
            messages.error(request, f"Client '{name}' was added, but failed to send welcome email: {e}")
    else:
        messages.success(request, f"Client '{name}' was successfully added. Welcome email sending is disabled.")

    return redirect('adminportal:clients')

@user_passes_test(is_admin)
def edit_client(request):
    if request.method == 'POST':
        client_id = request.POST.get('client_id')
        client = get_object_or_404(Client, id=client_id)
        user = get_object_or_404(User, email=client.email) # Assuming client email is unique and links to user

        # Store old values for comparison BEFORE updating the client object
        old_client_name = client.name
        old_client_email = client.email
        old_client_phone = client.phone
        old_client_status = client.status # Store old status

        client.name = request.POST.get('name')
        client.email = request.POST.get('email')
        client.phone = request.POST.get('phone')
        
        new_status = request.POST.get('status')
        system_settings = SystemSetting.objects.first()
        if system_settings and system_settings.user_status_management_enabled:
            if new_status in ['active', 'inactive']:
                client.status = new_status
            else:
                messages.error(request, 'Invalid status provided for client.')
                return redirect('adminportal:clients')
        else:
            # If status management is disabled, ensure status is not changed via this form
            client.status = old_client_status # Revert to old status if management is disabled
            messages.warning(request, 'User status management is disabled. Client status was not changed.')


        client.save()
        # Update associated User object's fields
        user.username = client.name
        user.email = client.email
        user.save()

        messages.success(request, "Client updated successfully.")

        # Prepare and send email notification if details changed
        changed_details = []
        if old_client_name != client.name:
            changed_details.append(f"Name: From '{old_client_name}' to '{client.name}'")
        if old_client_email != client.email:
            changed_details.append(f"Email: From '{old_client_email}' to '{client.email}'")
        if old_client_phone != client.phone:
            changed_details.append(f"Phone: From '{old_client_phone}' to '{client.phone}'")
        if old_client_status != client.status:
            changed_details.append(f"Status: From '{old_client_status.capitalize()}' to '{client.status.capitalize()}'")

        if changed_details:
            email_subject = "Your Client Account Details Have Been Updated"
            system_settings = SystemSetting.objects.first() # Ensure system_settings is available for the template
            email_html_content = render_to_string('emails/client_details_changed.html', {
                'client_name': client.name,
                'changed_details': changed_details,
                'timestamp': timezone.now(),
                'system_settings': system_settings, # Pass system_settings to the template
            })

            if system_settings and system_settings.default_from_email:
                try:
                    connection_params = {
                        'host': system_settings.smtp_host,
                        'port': system_settings.smtp_port,
                        'use_tls': system_settings.smtp_use_tls,
                        'use_ssl': system_settings.smtp_use_ssl,
                    }
                    if system_settings.smtp_username and system_settings.smtp_password:
                        connection_params['username'] = system_settings.smtp_username
                        connection_params['password'] = system_settings.smtp_password

                    connection = get_connection(**connection_params, fail_silently=False)

                    email_message = EmailMessage(
                        email_subject,
                        email_html_content,
                        system_settings.default_from_email, # Use default_from_email from SystemSetting
                        [client.email], # Send to the new email if it changed
                        connection=connection # Pass the explicit connection
                    )
                    email_message.content_subtype = "html"
                    email_message.send(fail_silently=False)
                    messages.info(request, "Client update notification email sent.")
                except Exception as e:
                    messages.error(request, f"Failed to send client update notification email: {e}")
            else:
                messages.warning(request, "Client update notification email not sent: Default From Email is not configured in system settings.")
            
    return redirect('adminportal:clients')

@user_passes_test(is_admin)
def delete_client(request, client_id):
    system_settings = SystemSetting.objects.first()
    if not (system_settings and system_settings.user_status_management_enabled):
        messages.error(request, 'User status management is currently disabled in system settings. Cannot delete client.')
        return redirect('adminportal:clients')

    client = get_object_or_404(Client, id=client_id)
    # Find the associated User object and delete it
    try:
        user = User.objects.get(email=client.email, role='client')
        user.delete()
        messages.success(request, f"Client '{client.name}' and associated user deleted successfully.")
    except User.DoesNotExist:
        messages.warning(request, f"Client '{client.name}' deleted, but no associated user found.")
    except Exception as e:
        messages.error(request, f"Error deleting associated user for client '{client.name}': {e}")
    
    client.delete() # Delete the Client object itself
    return redirect('adminportal:clients')

@user_passes_test(is_admin)
def employees_view(request):
    query = request.GET.get('q', '')
    per_page = int(request.GET.get('per_page', 10)) # Get per_page from request, default to 10
    highlight_id = request.GET.get('highlight_id')
    highlight_type = request.GET.get('highlight_type')

    employees_list = User.objects.filter(role='employee')
    
    if query:
        employees_list = employees_list.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query)
        )

    paginator = Paginator(employees_list, per_page)
    page = request.GET.get('page', 1)

    # If highlight_id is present, calculate the correct page
    if highlight_id and highlight_type == 'employee':
        try:
            target_employee = User.objects.get(id=highlight_id, role='employee')
            all_employee_ids = list(employees_list.values_list('id', flat=True))
            if target_employee.id in all_employee_ids:
                target_index = all_employee_ids.index(target_employee.id)
                target_page_number = (target_index // per_page) + 1
                page = str(target_page_number)
            else:
                highlight_id = None
                highlight_type = None
        except User.DoesNotExist:
            highlight_id = None
            highlight_type = None
        except Exception as e:
            print(f"Error calculating page for highlight_id: {e}")
            highlight_id = None
            highlight_type = None

    try:
        employees = paginator.page(page)
    except PageNotAnInteger:
        employees = paginator.page(1)
    except EmptyPage:
        employees = paginator.page(paginator.num_pages)

    # Calculate statistics
    total_employees = User.objects.filter(role='employee').count()
    total_tickets = Ticket.objects.count()
    avg_tickets_per_employee = total_tickets / total_employees if total_employees > 0 else 0
    
    # Find top performer (employee with most assigned tickets)
    top_performer = employees_list.annotate(
        ticket_count=Count('assigned_tickets')
    ).order_by('-ticket_count').first()
    
    context = {
        'employees': employees,
        'total_employees': total_employees,
        'total_tickets': total_tickets,
        'avg_tickets_per_employee': round(avg_tickets_per_employee, 1),
        'top_performer': top_performer,
        'search_query': query,
        'per_page': per_page,
        'highlight_id': highlight_id, # Pass highlight_id to template
        'highlight_type': highlight_type, # Pass highlight_type to template
    }
    
    return render(request, 'adminportal/employees.html', context)

@user_passes_test(is_admin)
def add_employee_page(request):
    return render(request, 'adminportal/add_employee.html')

@user_passes_test(is_admin)
@require_POST
def handle_add_employee_submission(request):
    name = request.POST.get('name')
    email = request.POST.get('email')
    specialization = request.POST.get('specialization')
    role = request.POST.get('role')

    if not (name and email and specialization and role):
        messages.error(request, "Please fill in all required fields (Name, Email, Specialization, Role).")
        return redirect('adminportal:add_employee') # Redirect back to the form page

    if User.objects.filter(email=email).exists():
        messages.error(request, 'A user with this email already exists.')
        return redirect('adminportal:add_employee') # Redirect back to the form page
    
    # Generate a random password for the new employee
    characters = string.ascii_letters + string.digits + string.punctuation
    default_password = ''.join(secrets.choice(characters) for i in range(12)) # 12-character random password

    system_settings = SystemSetting.objects.first()
    initial_status = 'active'
    if system_settings and system_settings.user_status_management_enabled:
        # If status management is enabled, new users are active by default, but could be changed later.
        # For now, we'll keep it active as there's no setting for default new user status other than role.
        pass

    # Create the User object for the employee, explicitly using the role from the form
    user = User.objects.create_user(
        username=name,
        email=email,
        role=role, # Use the role submitted from the form
        specialization=specialization,
        password=default_password, # create_user handles hashing
        status=initial_status, # Set initial status based on setting
    )
    # No need for user.save() here as create_user already saves

    # Construct the URL for the employee's page with a highlight parameter
    employee_url = reverse('adminportal:employees') + f'?highlight_id={user.id}'

    # Create a notification for the new employee creation
    Notification.objects.create(
        user=request.user, # The admin who created the employee
        content=f"New Employee Created: {name}",
        url=employee_url,
        target_id=user.id,
        target_type='employee'
    )

    # Generate password reset link
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_password_path = reverse('account_reset_password_from_key', kwargs={'uidb36': uid, 'key': token})
    reset_password_url = f"{request.scheme}://{request.get_host()}{reset_password_path}"

    # Render email content from template
    email_subject = "Welcome to Our Service - Your Employee Account Details"
    email_html_content = render_to_string('emails/employee_welcome.html', {
        'employee_name': name,
        'employee_email': email,
        'default_password': default_password,
        'reset_password_url': reset_password_url,
    })

    # Send email only if send_new_user_welcome_email is enabled
    if system_settings and system_settings.send_new_user_welcome_email:
        try:
            # Create an explicit connection using SystemSetting values
            connection_params = {
                'host': system_settings.smtp_host,
                'port': system_settings.smtp_port,
                'use_tls': system_settings.smtp_use_tls,
                'use_ssl': system_settings.smtp_use_ssl,
            }
            if system_settings.smtp_username and system_settings.smtp_password:
                connection_params['username'] = system_settings.smtp_username
                connection_params['password'] = system_settings.smtp_password

            connection = get_connection(**connection_params, fail_silently=False)

            email_message = EmailMessage(
                email_subject,
                email_html_content,
                system_settings.default_from_email, # Use default_from_email from SystemSetting
                [email],
                connection=connection # Pass the explicit connection
            )
            email_message.content_subtype = "html" # Main content is now HTML
            email_message.send(fail_silently=False)
            messages.success(request, f"Employee '{name}' was successfully added. An email with login details has been sent to {email}.")
        except Exception as e:
            messages.error(request, f"Employee '{name}' was added, but failed to send welcome email: {e}")
    else:
        messages.success(request, f"Employee '{name}' was successfully added. Welcome email sending is disabled.")

    return redirect('adminportal:employees')

def delete_employee(request, employee_id):
    system_settings = SystemSetting.objects.first()
    if not (system_settings and system_settings.user_status_management_enabled):
        messages.error(request, 'User status management is currently disabled in system settings. Cannot delete employee.')
        return redirect('adminportal:employees')

    employee = get_object_or_404(User, id=employee_id)
    if request.method == 'POST':
        employee_name = employee.username
        employee.delete()
        messages.success(request, f'Employee {employee_name} has been deleted successfully.')
    return redirect('adminportal:employees')

@user_passes_test(is_admin)
def edit_employee(request):
    if request.method == 'POST':
        employee_id = request.POST.get('employee_id')
        employee = get_object_or_404(User, id=employee_id, role='employee')
        
        # Store old values for comparison BEFORE updating the employee object
        old_employee_username = employee.username
        old_employee_email = employee.email
        old_employee_specialization = employee.specialization
        old_employee_status = employee.status

        employee.username = request.POST.get('name')
        employee.email = request.POST.get('email')
        employee.specialization = request.POST.get('specialization')
        
        # Ensure status is not None before assigning
        new_status = request.POST.get('status')
        system_settings = SystemSetting.objects.first()
        if system_settings and system_settings.user_status_management_enabled:
            if new_status in ['active', 'inactive']: # Validate status value
                employee.status = new_status
            else:
                messages.error(request, 'Invalid status provided for employee.')
                return redirect('adminportal:employees') # Or handle as appropriate
        else:
            # If status management is disabled, ensure status is not changed via this form
            employee.status = old_employee_status # Revert to old status if management is disabled
            messages.warning(request, 'User status management is disabled. Employee status was not changed.')

        employee.save()
        messages.success(request, 'Employee updated successfully!')

        # Prepare and send email notification if details changed
        changed_details = []
        if old_employee_username != employee.username:
            changed_details.append(f"Username: From '{old_employee_username}' to '{employee.username}'")
        if old_employee_email != employee.email:
            changed_details.append(f"Email: From '{old_employee_email}' to '{employee.email}'")
        if old_employee_specialization != employee.specialization:
            changed_details.append(f"Specialization: From '{old_employee_specialization}' to '{employee.specialization}'")
        if old_employee_status != employee.status:
            changed_details.append(f"Status: From '{old_employee_status.capitalize()}' to '{employee.status.capitalize()}'")

        if changed_details:
            email_subject = "Your Employee Account Details Have Been Updated"
            system_settings = SystemSetting.objects.first() # Ensure system_settings is available for the template
            email_html_content = render_to_string('emails/employee_details_changed.html', {
                'employee_name': employee.username,
                'changed_details': changed_details,
                'timestamp': timezone.now(),
                'system_settings': system_settings, # Pass system_settings to the template
            })

            if system_settings and system_settings.default_from_email:
                try:
                    from django.core.mail import get_connection # Import get_connection here
                    connection_params = {
                        'host': system_settings.smtp_host,
                        'port': system_settings.smtp_port,
                        'use_tls': system_settings.smtp_use_tls,
                        'use_ssl': system_settings.smtp_use_ssl,
                    }
                    if system_settings.smtp_username and system_settings.smtp_password:
                        connection_params['username'] = system_settings.smtp_username
                        connection_params['password'] = system_settings.smtp_password

                    connection = get_connection(**connection_params, fail_silently=False)

                    email_message = EmailMessage(
                        email_subject,
                        email_html_content,
                        system_settings.default_from_email, # Use default_from_email from SystemSetting
                        [employee.email], # Send to the new email if it changed
                        connection=connection # Pass the explicit connection
                    )
                    email_message.content_subtype = "html"
                    email_message.send(fail_silently=False)
                    messages.info(request, "Employee update notification email sent.")
                except Exception as e:
                    messages.error(request, f"Failed to send employee update notification email: {e}")
            else:
                messages.warning(request, "Employee update notification email not sent: Default From Email is not configured in system settings.")
            
        return redirect('adminportal:employees')
@user_passes_test(is_admin)
def toggle_employee_status(request, employee_id):
    if request.method == 'POST':
        system_settings = SystemSetting.objects.first()
        if not (system_settings and system_settings.user_status_management_enabled):
            messages.error(request, 'User status management is currently disabled in system settings.')
            return redirect('adminportal:employees')

        employee = get_object_or_404(User, id=employee_id, role='employee')
        old_status = employee.status # Store old status for comparison
        new_status = request.POST.get('status')
        if new_status in ['active', 'inactive']:
            employee.status = new_status.lower() # Ensure status is saved in lowercase
            employee.save()
            messages.success(request, f'Employee status updated to {employee.status.capitalize()}.')

            if new_status == 'inactive' and old_status != 'inactive':
                # Generate activation link
                uid = urlsafe_base64_encode(force_bytes(employee.pk))
                token = default_token_generator.make_token(employee)
                # Assuming your activation URL for employees is similar to clients
                activation_path = reverse('core:activate_employee_account', kwargs={'uidb64': uid, 'token': token})
                activation_url = f"{request.scheme}://{request.get_host()}{activation_path}"

                email_subject = "Your Employee Account Has Been Deactivated"
                email_html_content = render_to_string('emails/employee_deactivated.html', {
                    'employee_name': employee.username,
                    'activation_url': activation_url,
                    'system_settings': system_settings,
                })

                if system_settings and system_settings.default_from_email:
                    try:
                        from django.core.mail import get_connection # Import get_connection here
                        connection_params = {
                            'host': system_settings.smtp_host,
                            'port': system_settings.smtp_port,
                            'use_tls': system_settings.smtp_use_tls,
                            'use_ssl': system_settings.smtp_use_ssl,
                        }
                        if system_settings.smtp_username and system_settings.smtp_password:
                            connection_params['username'] = system_settings.smtp_username
                            connection_params['password'] = system_settings.smtp_password

                        connection = get_connection(**connection_params, fail_silently=False)

                        email_message = EmailMessage(
                            email_subject,
                            email_html_content,
                            system_settings.default_from_email,
                            [employee.email],
                            connection=connection
                        )
                        email_message.content_subtype = "html"
                        email_message.send(fail_silently=False)
                        messages.info(request, f"Deactivation email sent to {employee.email}.")
                    except Exception as e:
                        messages.error(request, f"Failed to send deactivation email: {e}")
                else:
                    messages.warning(request, "Deactivation email not sent: Default From Email is not configured.")
        else:
            messages.error(request, 'Invalid status provided.')
    return redirect('adminportal:employees')
def tickets_view(request):
    system_settings = SystemSetting.objects.first()
    if system_settings:
        system_settings.refresh_from_db() # Ensure latest data
    tickets_list = Ticket.objects.select_related('creator', 'technician', 'client')

    # Global Search
    query = request.GET.get('q', '').strip()
    if query:
        tickets_list = tickets_list.filter(Q(title__icontains=query) | Q(description__icontains=query))

    # Filter by Status, Priority, Assignee (from modal)
    status_filter = request.GET.get('status')
    priority_filter = request.GET.get('priority')
    technician_filter = request.GET.get('technician')
    client_filter = request.GET.get('client') # New client filter

    if status_filter:
        if status_filter == 'overdue':
            tickets_list = tickets_list.filter(deadline__lt=timezone.now()).exclude(status__in=['completed', 'rejected'])
        else:
            tickets_list = tickets_list.filter(status=status_filter)
    if priority_filter:
        tickets_list = tickets_list.filter(priority=priority_filter)
    if technician_filter:
        tickets_list = tickets_list.filter(technician_id=technician_filter)
    if client_filter: # Apply client filter
        tickets_list = tickets_list.filter(client_id=client_filter)

    # Sorting
    sort_by = request.GET.get('sort_by', 'created_at') # Default sort by created_at
    order = request.GET.get('order', 'desc') # Default order descending

    if sort_by in ['id', 'title', 'created_at', 'deadline']:
        if order == 'desc':
            tickets_list = tickets_list.order_by(f'-{sort_by}')
        else:
            tickets_list = tickets_list.order_by(sort_by)
    else:
        # Fallback for invalid sort_by parameters
        tickets_list = tickets_list.order_by('-created_at')
    
    # Pagination
    page = request.GET.get('page', 1)
    per_page = int(request.GET.get('per_page', 10)) # Get per_page from request, default to 10
    paginator = Paginator(tickets_list, per_page)

    highlight_id = request.GET.get('highlight_id')
    highlight_type = request.GET.get('highlight_type')

    # If highlight_id is present, calculate the correct page
    if highlight_id and highlight_type == 'ticket':
        try:
            target_ticket = Ticket.objects.get(id=highlight_id)
            all_ticket_ids = list(tickets_list.values_list('id', flat=True))
            if target_ticket.id in all_ticket_ids:
                target_index = all_ticket_ids.index(target_ticket.id)
                target_page_number = (target_index // per_page) + 1
                page = str(target_page_number)
            else:
                highlight_id = None
                highlight_type = None
        except Ticket.DoesNotExist:
            highlight_id = None
            highlight_type = None
        except Exception as e:
            print(f"Error calculating page for highlight_id: {e}")
            highlight_id = None
            highlight_type = None

    try:
        tickets = paginator.page(page)
    except PageNotAnInteger:
        tickets = paginator.page(1)
    except EmptyPage:
        tickets = paginator.page(paginator.num_pages)
    
    clients = Client.objects.all()
    technicians = User.objects.filter(role='employee')
    
    return render(request, 'adminportal/tickets.html', {
        'tickets': tickets,
        'clients': clients,
        'technicians': technicians,
        'highlight_id': highlight_id, # Pass highlight_id to template
        'highlight_type': highlight_type, # Pass highlight_type to template
    })


def delete_ticket(request):
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_id')
        if not ticket_id or not ticket_id.isdigit():
            messages.error(request, "Invalid or missing ticket ID.")
            return redirect('adminportal:tickets')
        ticket = get_object_or_404(Ticket, id=int(ticket_id))
        ticket.delete()
        messages.success(request, "Ticket deleted successfully.")
    return redirect('adminportal:tickets')

@user_passes_test(is_admin)
def create_ticket_page(request):
    clients = Client.objects.all()
    technicians = User.objects.filter(role='employee')
    system_settings = SystemSetting.objects.get_or_create(pk=1)[0]
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()

    context = {
        'clients': clients,
        'technicians': technicians,
        'system_settings': system_settings,
        'active_ticket_profile': active_ticket_profile,
    }
    return render(request, 'adminportal/create_ticket.html', context)

@user_passes_test(is_admin)
@require_POST
def handle_create_ticket_submission(request):
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
    
    title = request.POST.get('title')
    description = request.POST.get('description')
    priority = request.POST.get('priority')
    deadline = request.POST.get('deadline')
    client_id = request.POST.get('client')
    technician_id = request.POST.get('technician')

    # Use default priority and status from active_ticket_profile
    default_priority = active_ticket_profile.default_priority if active_ticket_profile else 'medium'
    default_status = active_ticket_profile.default_status if active_ticket_profile else 'pending'

    if technician_id:
        technician = get_object_or_404(User, id=technician_id)
        if technician.status == 'inactive':
            messages.error(request, "Ticket cannot be assigned to an inactive employee.")
            # Stay on the same page by redirecting back to the create_ticket_page
            return redirect('adminportal:create_ticket_page')

    ticket = Ticket(
        title=title,
        description=description,
        priority=priority if priority else default_priority, # Use form value or default
        status=default_status, # Always use default status from active ticket profile for new tickets
        deadline=deadline if deadline else None,
        client=get_object_or_404(Client, id=client_id),
        creator=request.user
    )
    if technician_id:
        ticket.technician = technician # Assign the fetched technician
    ticket.save()
    messages.success(request, "Ticket created successfully.")
    return redirect('adminportal:tickets')

@user_passes_test(is_admin)
def review_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            comment = Comment(
                ticket=ticket,
                content=content,
                user=request.user if request.user.is_authenticated else None # Assign the current user as the comment creator
            )
            comment.save()
            messages.success(request, 'Comment added successfully.')
            return redirect('adminportal:review_ticket', ticket_id=ticket.id)

    users = User.objects.all()
    system_settings = SystemSetting.objects.get_or_create(pk=1)[0] # Get the single instance of SystemSetting
    system_settings.refresh_from_db() # Ensure latest data
    
    # Fetch all comments and replies for the ticket, ordered for display
    # Order by created_at for main comments, and then by parent_comment's created_at for replies
    # This ensures replies appear after their parent, and are themselves ordered.
    # Use the related manager directly, and then order it
    # Fetch comments, ordering pinned comments first (most recent pinned first), then by creation date (most recent unpinned first)
    comments = ticket.comments.all().order_by('-is_pinned', '-created_at')

    context = {
        'ticket': ticket,
        'comments': comments, # Pass ordered comments to the template
        'users': users,
        'system_settings': system_settings, # Pass system settings to context
        'current_user_role': request.user.role, # Pass current user's role to context
    }
    return render(request, 'adminportal/review_ticket.html', context)

@user_passes_test(is_admin)
def view_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    users = User.objects.all()
    system_settings = SystemSetting.objects.get_or_create(pk=1)[0]
    
    comments = ticket.comments.all().order_by('-is_pinned', '-created_at')

    highlight_id = request.GET.get('highlight_id')
    highlight_type = request.GET.get('highlight_type')

    context = {
        'ticket': ticket,
        'comments': comments,
        'users': users,
        'system_settings': system_settings,
        'current_user_role': request.user.role,
        'show_approval_buttons': False, # Explicitly set to False for this view
        'highlight_id': highlight_id, # Pass highlight_id to template
        'highlight_type': highlight_type, # Pass highlight_type to template
    }
    return render(request, 'adminportal/view_ticket.html', context)

@require_POST
def approve_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if ticket.status == 'pending_approval':
        ticket.status = 'completed'
        ticket.resolved_at = timezone.now() # Set resolved_at timestamp
        ticket.save()

        if ticket.technician:
            # Create in-app notification
            Notification.objects.create(
                user=ticket.technician,
                content=f"Ticket #{ticket.id} was approved and marked as completed.",
                url=reverse('employeeportal:ticket_detail_page', args=[ticket.id]),
                target_id=ticket.id,
                target_type='ticket'
            )

            # Send email notification
            system_settings = SystemSetting.objects.first()
            if system_settings and system_settings.default_from_email:
                view_ticket_url = f"{request.scheme}://{request.get_host()}{reverse('employeeportal:ticket_detail_page', args=[ticket.id])}"
                email_subject = f"Ticket #{ticket.id} Approved: Completed"
                email_html_content = render_to_string('emails/ticket_approved.html', {
                    'ticket': ticket,
                    'technician_name': ticket.technician.username,
                    'view_ticket_url': view_ticket_url,
                    'system_settings': system_settings,
                    'request': request, # Pass request for scheme and host in email template
                })

                try:
                    from django.core.mail import get_connection
                    connection_params = {
                        'host': system_settings.smtp_host,
                        'port': system_settings.smtp_port,
                        'use_tls': system_settings.smtp_use_tls,
                        'use_ssl': system_settings.smtp_use_ssl,
                    }
                    if system_settings.smtp_username and system_settings.smtp_password:
                        connection_params['username'] = system_settings.smtp_username
                        connection_params['password'] = system_settings.smtp_password

                    connection = get_connection(**connection_params, fail_silently=False)

                    email_message = EmailMessage(
                        email_subject,
                        email_html_content,
                        system_settings.default_from_email,
                        [ticket.technician.email],
                        connection=connection
                    )
                    email_message.content_subtype = "html"
                    email_message.send(fail_silently=False)
                    messages.success(request, "Ticket approved successfully. Email notification sent to technician.")
                except Exception as e:
                    messages.error(request, f"Ticket approved, but failed to send email notification: {e}")
            else:
                messages.warning(request, "Ticket approved successfully. Email not sent: Default From Email is not configured.")
        else:
            messages.success(request, "Ticket approved successfully. No technician assigned to notify.")
    else:
        messages.warning(request, "Only tickets pending approval can be approved.")
    return redirect('adminportal:tickets')

@require_POST
def reject_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    rejection_reason = request.POST.get('rejection_reason', 'No reason provided.')
    if ticket.status == 'pending_approval':
        # Store the current technician before changing status
        previous_technician = ticket.technician
        
        ticket.status = 'pending'
        ticket.save()

        if previous_technician:
            # Create in-app notification
            Notification.objects.create(
                user=previous_technician,
                content=f"Ticket #{ticket.id} was rejected. Reason: {rejection_reason}",
                url=reverse('employeeportal:ticket_detail_page', args=[ticket.id]), # Link to employee portal ticket detail
                target_id=ticket.id,
                target_type='ticket'
            )

            # Send email notification
            system_settings = SystemSetting.objects.first()
            if system_settings and system_settings.default_from_email:
                redo_ticket_url = f"{request.scheme}://{request.get_host()}{reverse('employeeportal:ticket_detail_page', args=[ticket.id])}"
                email_subject = f"Ticket #{ticket.id} Rejected: Please Redo"
                email_html_content = render_to_string('emails/ticket_rejected.html', {
                    'ticket': ticket,
                    'technician_name': previous_technician.username,
                    'rejection_reason': rejection_reason,
                    'redo_ticket_url': redo_ticket_url,
                    'system_settings': system_settings,
                    'request': request, # Pass request for scheme and host in email template
                })

                try:
                    from django.core.mail import get_connection
                    connection_params = {
                        'host': system_settings.smtp_host,
                        'port': system_settings.smtp_port,
                        'use_tls': system_settings.smtp_use_tls,
                        'use_ssl': system_settings.smtp_use_ssl,
                    }
                    if system_settings.smtp_username and system_settings.smtp_password:
                        connection_params['username'] = system_settings.smtp_username
                        connection_params['password'] = system_settings.smtp_password

                    connection = get_connection(**connection_params, fail_silently=False)

                    email_message = EmailMessage(
                        email_subject,
                        email_html_content,
                        system_settings.default_from_email,
                        [previous_technician.email],
                        connection=connection
                    )
                    email_message.content_subtype = "html"
                    email_message.send(fail_silently=False)
                    messages.warning(request, "Ticket has been rejected and returned to the technician. Email notification sent.")
                except Exception as e:
                    messages.error(request, f"Ticket rejected, but failed to send email notification: {e}")
            else:
                messages.warning(request, "Ticket has been rejected and returned to the technician. Email not sent: Default From Email is not configured.")
        else:
            messages.warning(request, "Ticket has been rejected and returned to pending status. No technician assigned to notify.")
    else:
        messages.error(request, "Only tickets pending approval can be rejected.")
    return redirect('adminportal:tickets')

def update_ticket(request):
    if request.method == "POST":
        ticket_id = request.POST.get("ticket_id")
        ticket = get_object_or_404(Ticket, id=ticket_id)
        
        # Update ticket fields
        ticket.title = request.POST.get("title")
        ticket.description = request.POST.get("description")
        ticket.priority = request.POST.get("priority")
        ticket.deadline = request.POST.get("deadline")
        
        # Handle technician assignment
        technician_id = request.POST.get("technician")
        if technician_id:
            try:
                ticket.technician = get_object_or_404(User, id=technician_id, role='employee')
            except:
                ticket.technician = None
        else:
            ticket.technician = None
            
        ticket.save()
        
        # Check if this is an AJAX request (for Save & Keep Editing)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or "keep_editing" in request.POST:
            # Return JSON response for AJAX requests
            return JsonResponse({
                'success': True,
                'message': 'Ticket updated successfully!',
                'ticket_id': ticket.id
            })
        else:
            # Show success message for regular form submission
            messages.success(request, "Ticket updated successfully.")
            # Regular save - close modal and return to list
            return redirect('adminportal:tickets')
    else:
        return redirect('adminportal:tickets')

@user_passes_test(is_admin)
@require_POST
def assign_ticket(request):
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_id')
        employee_id = request.POST.get('employee_id')

        try:
            ticket = Ticket.objects.get(pk=ticket_id)
            employee = User.objects.get(pk=employee_id, role='employee')
            ticket.technician = employee
            ticket.save()

            # Create notification for the assigned employee
            # Create in-app notification
            Notification.objects.create(
                user=employee,
                content=f"You have been assigned a new ticket: {ticket.title}",
                url=reverse('employeeportal:ticket_detail_page', args=[ticket.id]),
                target_id=ticket.id,
                target_type='ticket'
            )

            # Send email notification
            system_settings = SystemSetting.objects.first()
            if system_settings and system_settings.default_from_email:
                view_ticket_url = f"{request.scheme}://{request.get_host()}{reverse('employeeportal:ticket_detail_page', args=[ticket.id])}"
                email_subject = f"New Ticket Assigned: #{ticket.id} - {ticket.title}"
                email_html_content = render_to_string('emails/ticket_assigned.html', {
                    'ticket': ticket,
                    'technician_name': employee.username,
                    'view_ticket_url': view_ticket_url,
                    'system_settings': system_settings,
                    'request': request, # Pass request for scheme and host in email template
                })

                try:
                    from django.core.mail import get_connection
                    connection_params = {
                        'host': system_settings.smtp_host,
                        'port': system_settings.smtp_port,
                        'use_tls': system_settings.smtp_use_tls,
                        'use_ssl': system_settings.smtp_use_ssl,
                    }
                    if system_settings.smtp_username and system_settings.smtp_password:
                        connection_params['username'] = system_settings.smtp_username
                        connection_params['password'] = system_settings.smtp_password

                    connection = get_connection(**connection_params, fail_silently=False)

                    email_message = EmailMessage(
                        email_subject,
                        email_html_content,
                        system_settings.default_from_email,
                        [employee.email],
                        connection=connection
                    )
                    email_message.content_subtype = "html"
                    email_message.send(fail_silently=False)
                    messages.success(request, f"✅ Ticket {ticket.id} assigned to {employee.username} successfully. Email notification sent.")
                except Exception as e:
                    messages.error(request, f"⚠️ Ticket {ticket.id} assigned to {employee.username}, but failed to send email notification: {e}")
            else:
                messages.warning(request, f"✅ Ticket {ticket.id} assigned to {employee.username} successfully. Email not sent: Default From Email is not configured.")
        except Ticket.DoesNotExist:
            messages.error(request, "⚠️ Ticket not found.")
        except User.DoesNotExist:
            messages.error(request, "⚠️ Employee not found.")
        except Exception as e:
            messages.error(request, f"⚠️ Error assigning ticket: {e}")
        
        return redirect('adminportal:tickets')

@user_passes_test(is_admin)
@require_POST
def reassign_ticket(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            ticket_id = data.get('ticket_id')
            new_technician_id = data.get('new_technician_id')

            ticket = get_object_or_404(Ticket, id=ticket_id)
            
            if not new_technician_id:
                ticket.technician = None
                ticket.save()
                return JsonResponse({'success': True, 'message': 'Ticket unassigned successfully.'})

            new_technician = get_object_or_404(User, id=new_technician_id, role='employee')
            
            old_technician = ticket.technician # Store the old technician before reassignment

            if old_technician == new_technician:
                return JsonResponse({'success': False, 'message': 'Ticket is already assigned to this technician.'})

            ticket.technician = new_technician
            ticket.save()

            # Send notification and email if reassigned to a new technician
            if new_technician:
                # Create in-app notification for the new technician
                Notification.objects.create(
                    user=new_technician,
                    content=f"Ticket #{ticket.id} was reassigned to you: {ticket.title}",
                    url=reverse('employeeportal:ticket_detail_page', args=[ticket.id]),
                    target_id=ticket.id,
                    target_type='ticket'
                )

                # Send email notification to the new technician
                system_settings = SystemSetting.objects.first()
                if system_settings and system_settings.default_from_email:
                    view_ticket_url = f"{request.scheme}://{request.get_host()}{reverse('employeeportal:ticket_detail_page', args=[ticket.id])}"
                    email_subject = f"Ticket #{ticket.id} Reassigned: {ticket.title}"
                    email_html_content = render_to_string('emails/ticket_reassigned.html', {
                        'ticket': ticket,
                        'technician_name': new_technician.username,
                        'view_ticket_url': view_ticket_url,
                        'system_settings': system_settings,
                        'request': request,
                    })

                    try:
                        from django.core.mail import get_connection
                        connection_params = {
                            'host': system_settings.smtp_host,
                            'port': system_settings.smtp_port,
                            'use_tls': system_settings.smtp_use_tls,
                            'use_ssl': system_settings.smtp_use_ssl,
                        }
                        if system_settings.smtp_username and system_settings.smtp_password:
                            connection_params['username'] = system_settings.smtp_username
                            connection_params['password'] = system_settings.smtp_password

                        connection = get_connection(**connection_params, fail_silently=False)

                        email_message = EmailMessage(
                            email_subject,
                            email_html_content,
                            system_settings.default_from_email,
                            [new_technician.email],
                            connection=connection
                        )
                        email_message.content_subtype = "html"
                        email_message.send(fail_silently=False)
                        messages.success(request, f"✅ Ticket {ticket.id} reassigned to {new_technician.username} successfully. Email notification sent.")
                    except Exception as e:
                        messages.error(request, f"⚠️ Ticket {ticket.id} reassigned to {new_technician.username}, but failed to send email notification: {e}")
                else:
                    messages.warning(request, f"✅ Ticket {ticket.id} reassigned to {new_technician.username} successfully. Email not sent: Default From Email is not configured.")
            elif not new_technician and old_technician:
                # If ticket was unassigned
                messages.success(request, 'Ticket unassigned successfully.')
            
            return JsonResponse({'success': True, 'message': f'The ticket reassigned to {new_technician.username} successfully.' if new_technician else 'Ticket unassigned successfully.'})
        except Ticket.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Ticket not found.'}, status=404)
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'New technician not found or is not an employee.'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)


@user_passes_test(is_admin)
@require_POST
def bulk_assign_tickets(request):
    """
    Handle bulk assignment of selected tickets to a technician.
    Expects a list of ticket IDs and an employee ID in the POST data (JSON).
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            ticket_ids = data.get('ticket_ids', [])
            employee_id = data.get('employee_id')

            if not ticket_ids:
                return JsonResponse({'success': False, 'message': 'No tickets selected for assignment.'}, status=400)
            if not employee_id:
                return JsonResponse({'success': False, 'message': 'No employee selected for assignment.'}, status=400)

            employee = get_object_or_404(User, id=employee_id, role='employee')
            
            tickets_to_assign = Ticket.objects.filter(id__in=ticket_ids)
            
            # Check if any selected ticket is already assigned
            assigned_tickets_in_selection = tickets_to_assign.exclude(technician=None)
            if assigned_tickets_in_selection.exists():
                messages.error(request, "⚠️ Cannot assign tickets that are already assigned. Please use 'Reassign selected' for these tickets.")
                return JsonResponse({'success': False, 'message': 'Cannot assign tickets that are already assigned. Please use \'Reassign selected\' for these tickets.'}, status=400)

            assigned_count = 0
            for ticket in tickets_to_assign:
                # Only assign if currently unassigned
                if ticket.technician is None:
                    ticket.technician = employee
                    ticket.save()
                    assigned_count += 1
            
            if assigned_count > 0:
                messages.success(request, f'✅ Successfully assigned {assigned_count} ticket(s) to {employee.username}.')
                return JsonResponse({'success': True, 'message': f'Successfully assigned {assigned_count} ticket(s) to {employee.username}.'})
            else:
                messages.info(request, 'No new assignments were made (selected tickets might already be assigned).')
                return JsonResponse({'success': False, 'message': 'No new assignments were made (selected tickets might already be assigned).'})

        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Selected employee not found or is not an employee.'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

@user_passes_test(is_admin)
@require_POST
def bulk_reassign_tickets(request):
    """
    Handle bulk re-assignment of selected tickets to a technician.
    Expects a list of ticket IDs and an employee ID in the POST data (JSON).
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            ticket_ids = data.get('ticket_ids', [])
            employee_id = data.get('employee_id')

            if not ticket_ids:
                return JsonResponse({'success': False, 'message': 'No tickets selected for re-assignment.'}, status=400)
            
            new_technician = None
            if employee_id: # Employee ID can be empty to unassign
                new_technician = get_object_or_404(User, id=employee_id, role='employee')
            
            tickets_to_reassign = Ticket.objects.filter(id__in=ticket_ids)

            # Check if any selected ticket is unassigned
            unassigned_tickets_in_selection = tickets_to_reassign.filter(technician=None)
            if unassigned_tickets_in_selection.exists():
                messages.error(request, "⚠️ Cannot reassign unassigned tickets. Please use 'Assign selected' for these tickets.")
                return JsonResponse({'success': False, 'message': 'Cannot reassign unassigned tickets. Please use \'Assign selected\' for these tickets.'}, status=400)

            reassigned_count = 0
            for ticket in tickets_to_reassign:
                # Only reassign if currently assigned and different from new technician
                if ticket.technician is not None and ticket.technician != new_technician:
                    old_technician = ticket.technician # Store old technician for notification if needed
                    ticket.technician = new_technician
                    ticket.save()
                    reassigned_count += 1

                    # Send email notification to the new technician
                    if new_technician:
                        system_settings = SystemSetting.objects.first()
                        if system_settings and system_settings.default_from_email:
                            view_ticket_url = f"{request.scheme}://{request.get_host()}{reverse('employeeportal:ticket_detail_page', args=[ticket.id])}"
                            email_subject = f"Ticket #{ticket.id} Reassigned: {ticket.title}"
                            email_html_content = render_to_string('emails/ticket_reassigned.html', {
                                'ticket': ticket,
                                'technician_name': new_technician.username,
                                'view_ticket_url': view_ticket_url,
                                'system_settings': system_settings,
                                'request': request, # Pass request for scheme and host in email template
                            })

                            try:
                                from django.core.mail import get_connection
                                connection_params = {
                                    'host': system_settings.smtp_host,
                                    'port': system_settings.smtp_port,
                                    'use_tls': system_settings.smtp_use_tls,
                                    'use_ssl': system_settings.smtp_use_ssl,
                                }
                                if system_settings.smtp_username and system_settings.smtp_password:
                                    connection_params['username'] = system_settings.smtp_username
                                    connection_params['password'] = system_settings.smtp_password

                                connection = get_connection(**connection_params, fail_silently=False)

                                email_message = EmailMessage(
                                    email_subject,
                                    email_html_content,
                                    system_settings.default_from_email,
                                    [new_technician.email],
                                    connection=connection
                                )
                                email_message.content_subtype = "html"
                                email_message.send(fail_silently=False)
                                # No message.success here, as it's handled below for the overall bulk action
                            except Exception as e:
                                # Log error but don't fail the entire bulk operation
                                print(f"Error sending reassignment email for ticket {ticket.id} to {new_technician.email}: {e}")
                
            if reassigned_count > 0:
                technician_name = new_technician.username if new_technician else 'Unassigned'
                messages.success(request, f'✅ Successfully re-assigned {reassigned_count} ticket(s) to {technician_name}.')
                return JsonResponse({'success': True, 'message': f'Successfully re-assigned {reassigned_count} ticket(s) to {technician_name}.'})
            else:
                messages.info(request, 'No new re-assignments were made (tickets might already be assigned to this technician or no valid assigned tickets were selected).')
                return JsonResponse({'success': False, 'message': 'No new re-assignments were made (tickets might already be assigned to this technician or no valid assigned tickets were selected).'})

        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Selected employee not found or is not an employee.'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)


@user_passes_test(is_admin)
@require_POST
def validate_bulk_action(request):
    """
    Validates if selected tickets are suitable for a given bulk action (assign/reassign).
    """
    try:
        data = json.loads(request.body)
        ticket_ids = data.get('ticket_ids', [])
        action = data.get('action')

        if not ticket_ids:
            return JsonResponse({'success': False, 'message': 'No tickets selected.'}, status=400)

        tickets = Ticket.objects.filter(id__in=ticket_ids)
        
        if action == 'assign':
            # For 'assign', we only process unassigned tickets from the selection
            eligible_tickets = tickets.filter(technician=None)
            eligible_ticket_ids = list(eligible_tickets.values_list('id', flat=True))
            
            message = f'{len(eligible_ticket_ids)} ticket(s) are ready for assignment.'
            if len(eligible_ticket_ids) == 0:
                message = 'No unassigned tickets selected for assignment.'
            elif len(eligible_ticket_ids) < len(ticket_ids):
                message += f' Note: {len(ticket_ids) - len(eligible_ticket_ids)} selected ticket(s) were already assigned and excluded.'
            
            return JsonResponse({'success': True, 'message': message, 'eligible_ticket_ids': eligible_ticket_ids})
        
        elif action == 'reassign_selected':
            # For 'reassign', we only process assigned tickets from the selection
            eligible_tickets = tickets.exclude(technician=None)
            eligible_ticket_ids = list(eligible_tickets.values_list('id', flat=True))

            message = f'{len(eligible_ticket_ids)} ticket(s) are ready for re-assignment.'
            if len(eligible_ticket_ids) == 0:
                message = 'No assigned tickets selected for re-assignment.'
            elif len(eligible_ticket_ids) < len(ticket_ids):
                message += f' Note: {len(ticket_ids) - len(eligible_ticket_ids)} selected ticket(s) were unassigned and excluded.'

            return JsonResponse({'success': True, 'message': message, 'eligible_ticket_ids': eligible_ticket_ids})
        
        else:
            return JsonResponse({'success': False, 'message': 'Invalid action specified for validation.'}, status=400)

    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'An error occurred during validation: {str(e)}'}, status=500)


from django.contrib.auth import update_session_auth_hash
from .forms import ChangePasswordForm, SystemSettingsForm, TicketConfigurationForm, UsersAuthenticationForm, NotificationsEmailsForm, TicketCommentsForm
from core.models import SystemSetting
from django.core.mail import send_mail, get_connection
from django.conf import settings

@user_passes_test(is_admin)
def test_smtp_connection(request):
    if request.method == 'POST':
        system_settings = SystemSetting.objects.first()
        if not system_settings:
            return JsonResponse({'success': False, 'message': 'System settings not found.'}, status=400)

        # Use settings from the SystemSetting model
        smtp_host = system_settings.smtp_host
        smtp_port = system_settings.smtp_port
        smtp_username = system_settings.smtp_username
        smtp_password = system_settings.smtp_password
        default_from_email = system_settings.default_from_email

        if not all([smtp_host, smtp_port, smtp_username, smtp_password, default_from_email]):
            return JsonResponse({'success': False, 'message': 'All SMTP settings (Host, Port, Username, Password, Default From Email) must be configured.'}, status=400)

        try:
            # Attempt to establish a connection and send a dummy email
            connection_params = {
                'host': smtp_host,
                'port': smtp_port,
                'use_tls': system_settings.smtp_use_tls,
                'use_ssl': system_settings.smtp_use_ssl,
            }
            if smtp_username and smtp_password:
                connection_params['username'] = smtp_username
                connection_params['password'] = smtp_password

            connection = get_connection(**connection_params, fail_silently=False)

            email_message = EmailMessage(
                'SMTP Connection Test',
                'This is a test email from your Django application to verify SMTP settings.',
                default_from_email,
                [default_from_email], # Send test email to the configured sender email
                connection=connection,
            )
            email_message.content_subtype = "html" # Main content is now HTML
            email_message.send(fail_silently=False)
            return JsonResponse({'success': True, 'message': 'SMTP connection successful! Test email sent.'})
        except Exception as e:
            # Log the full exception for debugging purposes
            import logging
            logger = logging.getLogger(__name__)
            logger.exception("SMTP connection test failed:")
            return JsonResponse({'success': False, 'message': f'SMTP connection failed: {str(e)}. Please check your SMTP settings and ensure the server is reachable.'})
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

@user_passes_test(is_admin)
def profile_settings(request):
    user = request.user
    if request.method == 'POST':
        if 'profile_picture' in request.FILES:
            # Handle profile picture upload
            user.profile_picture = request.FILES['profile_picture']
            user.save()
            messages.success(request, 'Your profile picture was successfully updated!')
            return redirect('adminportal:profile_settings')
        elif 'clear_profile_picture' in request.POST:
            # Handle clearing profile picture
            if user.profile_picture:
                user.profile_picture.delete(save=False) # Delete the file from storage
                user.profile_picture = None # Clear the field
                user.save()
                messages.success(request, 'Your profile picture was successfully removed!')
            else:
                messages.info(request, 'You do not have a profile picture to remove.')
            return redirect('adminportal:profile_settings')
        else:
            # Handle password change form submission
            form = ChangePasswordForm(user, request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)  # Important!
                messages.success(request, 'Your password was successfully updated!')
                return redirect('adminportal:profile_settings')
            else:
                messages.error(request, 'Please correct the error below.')
    else:
        form = ChangePasswordForm(user)

    system_settings = SystemSetting.objects.first()
    date_format = system_settings.date_format if system_settings else "M d, Y" # Default if no settings
    system_timezone = system_settings.timezone if system_settings else "UTC" # Default if no settings
    
    completed_tickets = Ticket.objects.filter(creator=user, status='completed').count()
    pending_tickets = Ticket.objects.filter(creator=user, status='pending').count()

    # Fetch additional data for the profile overview
    total_tickets_overall = Ticket.objects.count()
    total_clients = Client.objects.count()
    total_employees = User.objects.filter(role='employee').count()

    # Assuming admin's address and contact email can be retrieved from the current user or system settings
    # For now, let's use placeholder values or try to get them from the user object if available
    admin_address = "N/A" # Placeholder, update if there's a field for this in User or SystemSetting
    admin_contact_email = user.email # Use the admin's email

    # Fetch user's activities
    user_tickets_created = Ticket.objects.filter(creator=user).annotate(
        activity_type=Value('ticket_created', output_field=CharField()),
        activity_date=F('created_at')
    )
    user_tickets_assigned = Ticket.objects.filter(technician=user).annotate(
        activity_type=Value('ticket_assigned', output_field=CharField()),
        activity_date=F('created_at')
    )
    user_comments = Comment.objects.filter(user=user).annotate(
        activity_type=Value('comment_made', output_field=CharField()),
        activity_date=F('created_at')
    )
    user_notifications = Notification.objects.filter(user=user).annotate(
        activity_type=Value('notification_received', output_field=CharField()),
        activity_date=F('created_at')
    )

    # Combine all activities and order them by date
    all_activities = list(user_tickets_created) + \
                     list(user_tickets_assigned) + \
                     list(user_comments) + \
                     list(user_notifications)
    
    all_activities.sort(key=lambda x: x.activity_date, reverse=True) # Sort by activity_date descending

    context = {
        'user': user,
        'form': form,
        'completed_tickets': completed_tickets,
        'pending_tickets': pending_tickets,
        'user_tickets': Ticket.objects.filter(Q(creator=user) | Q(technician=user)).order_by('-created_at'), # Keep for the 'Tickets' tab
        'date_format': date_format,
        'system_timezone': system_timezone, # Pass system timezone to template
        'now': timezone.now(), # Pass current time for overdue calculation
        'total_tickets_overall': total_tickets_overall,
        'total_clients': total_clients,
        'total_employees': total_employees,
        'admin_address': admin_address,
        'admin_contact_email': admin_contact_email,
        'all_activities': all_activities, # Pass all activities to the template
    }
    return render(request, 'adminportal/profile_settings.html', context)

def global_search(request):
    query = request.GET.get('q', '').strip()
    results = []
    if query:
        tickets = Ticket.objects.filter(
            Q(title__icontains=query) | Q(client__name__icontains=query)
)[:5]
        for t in tickets:
            results.append({
                'type': 'Ticket',
                'label': f"{t.title} (#{t.id})",
                'url': f"/admin/tickets/{t.id}/"
            })
        clients = Client.objects.filter(
            Q(name__icontains=query) | Q(email__icontains=query)
        )[:5]
        for c in clients:
            results.append({
                'type': 'Client',
                'label': c.name,
                'url': f"/admin/clients/{c.id}/"
            })
        employees = User.objects.filter(
            Q(name__icontains=query) | Q(email__icontains=query),
            role='employee'
        )[:5]
        for e in employees:
            results.append({
                'type': 'Employee',
                'label': e.name,
                'url': f"/admin/employees/{e.id}/"
            })
    return JsonResponse({'results': results})

def search_all(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse({'tickets': [], 'clients': [], 'employees': []})
    tickets = Ticket.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))[:5]
    clients = Client.objects.filter(Q(name__icontains=query) | Q(email__icontains=query))[:5]
    employees = User.objects.filter(
        Q(name__icontains=query) | Q(email__icontains=query), role='employee'
    )[:5]
    return JsonResponse({
        'tickets': [{'id': t.id, 'title': t.title} for t in tickets],
        'clients': [{'id': c.id, 'name': c.name} for c in clients],
        'employees': [{'id': e.id, 'name': e.name} for e in employees]
    })

@user_passes_test(is_admin)
def global_search_results_view(request):
    query = request.GET.get('q', '').strip()
    tickets = []
    clients = []
    employees = []

    if query:
        tickets = Ticket.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).order_by('-created_at')[:20] # Limit results for full page
        
        clients = Client.objects.filter(
            Q(name__icontains=query) | Q(email__icontains=query)
        ).order_by('name')[:20]
        
        employees = User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query),
            role='employee'
        ).order_by('username')[:20]

    context = {
        'search_query': query,
        'tickets': tickets,
        'clients': clients,
        'employees': employees,
    }
    return render(request, 'adminportal/global_search_results.html', context)

@user_passes_test(is_admin)
@login_required
def settings_view(request):
    system_settings_instance, created = SystemSetting.objects.get_or_create(pk=1)
    if system_settings_instance:
        system_settings_instance.refresh_from_db() # Ensure latest data
    ticket_profiles = TicketConfigurationProfile.objects.all().order_by('created_at') # Order by creation date for new profiles to appear at the bottom
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
    
    user_theme_preference = request.user.theme_preference if request.user.is_authenticated else 'light'

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'system_settings':
            form = SystemSettingsForm(request.POST, request.FILES, instance=system_settings_instance)
            if form.is_valid():
                system_setting = form.save()
                # Activate the selected timezone immediately after saving
                timezone.activate(system_setting.timezone)
                messages.success(request, "System Settings updated successfully!")
            else:
                messages.error(request, "Error updating System Settings. Please check the form.")
                system_settings_form = form # Pass the invalid form back to context
        elif form_type == 'ticket_configuration':
            profile_id = request.POST.get('profile_id')
            if profile_id:
                profile_instance = get_object_or_404(TicketConfigurationProfile, id=profile_id)
                form = TicketConfigurationForm(request.POST, instance=profile_instance)
            else:
                form = TicketConfigurationForm(request.POST) # For creating new profile

            if form.is_valid():
                print("TicketConfigurationForm is valid!") # Debug print
                new_profile = form.save(commit=False)
                if new_profile.is_active:
                    # Deactivate all other profiles if this one is set to active
                    TicketConfigurationProfile.objects.exclude(id=new_profile.id).update(is_active=False)
                new_profile.save()
                messages.success(request, "Ticket Configuration Profile updated successfully!")
            else:
                print("TicketConfigurationForm is NOT valid. Errors:", form.errors) # Debug print
                # Check for the specific "name already exists" error on new profile creation
                if not profile_id and 'name' in form.errors and 'Ticket configuration profile with this Name already exists.' in form.errors['name']:
                    # This is likely an unintended re-submission of a new profile form
                    # with an existing name. Just show a warning message.
                    messages.warning(request, "Attempted to create a profile with an existing name. This might be an unintended form re-submission.")
                else:
                    messages.error(request, "Error updating Ticket Configuration Profile. Please check the form.")
                    ticket_config_form = form # Pass the invalid form back to context
        elif form_type == 'users_authentication':
            form = UsersAuthenticationForm(request.POST, instance=system_settings_instance)
            if form.is_valid():
                form.save()
                messages.success(request, "Users & Authentication Settings updated successfully!")
            else:
                messages.error(request, "Error updating Users & Authentication Settings. Please check the form.")
                users_auth_form = form # Pass the invalid form back to context
        elif form_type == 'notifications_emails':
            form = NotificationsEmailsForm(request.POST, instance=system_settings_instance)
            if form.is_valid():
                # Before saving, check if send_new_user_welcome_email is being enabled
                # and if default_from_email is provided.
                if form.cleaned_data.get('send_new_user_welcome_email') and not form.cleaned_data.get('default_from_email'):
                    messages.error(request, "Cannot enable 'Send New User Welcome Email' without a 'Default From Email' address.")
                    notifications_emails_form = form # Pass the invalid form back to context
                else:
                    form.save()
                    messages.success(request, "Notifications & Emails Settings updated successfully!")
            else:
                messages.error(request, "Error updating Notifications & Emails Settings. Please check the form.")
                notifications_emails_form = form # Pass the invalid form back to context
        elif form_type == 'ticket_comments':
            form = TicketCommentsForm(request.POST, instance=system_settings_instance)
            if form.is_valid():
                form.save()
                messages.success(request, "Ticket Comments Settings updated successfully!")
            else:
                messages.error(request, "Error updating Ticket Comments Settings. Please check the form.")
                ticket_comments_form = form # Pass the invalid form back to context
        elif form_type == 'personalization_display':
            # Handle Personalization & Display form submission
            user = request.user
        elif form_type == 'integrations':
            messages.error(request, "Integrations Settings are not available.")
        else:
                messages.error(request, "Invalid form submission.")
    
    # Re-fetch active_ticket_profile and ticket_profiles after any POST request to ensure UI reflects latest state
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
    ticket_profiles = TicketConfigurationProfile.objects.all().order_by('created_at') # Re-fetch all profiles

    # Initialize all forms for GET request or initial display (if not already set by POST)
    if 'system_settings_form' not in locals():
        system_settings_form = SystemSettingsForm(instance=system_settings_instance)
    
    if 'ticket_config_form' not in locals():
        if active_ticket_profile:
            ticket_config_form = TicketConfigurationForm(instance=active_ticket_profile)
        else:
            ticket_config_form = TicketConfigurationForm() # For creating a new one if none exist

    if 'users_auth_form' not in locals():
        users_auth_form = UsersAuthenticationForm(instance=system_settings_instance) # Initialize with instance
    
    if 'notifications_emails_form' not in locals():
        notifications_emails_form = NotificationsEmailsForm(instance=system_settings_instance) # Initialize with instance
    
    if 'ticket_comments_form' not in locals():
        ticket_comments_form = TicketCommentsForm(instance=system_settings_instance) # Initialize the new form with instance

    context = {
        'system_settings_form': system_settings_form,
        'ticket_config_form': ticket_config_form,
        'users_auth_form': users_auth_form,
        'notifications_emails_form': notifications_emails_form,
        'ticket_comments_form': ticket_comments_form, # Add to context
        'ticket_profiles': ticket_profiles,
        'active_ticket_profile': active_ticket_profile,
        'user_theme_preference': system_settings_instance.default_theme, # Use system default theme
        'user_accent_color': request.user.accent_color if request.user.is_authenticated else '#007bff', # Keep user's accent color
        'user_language_preference': request.user.language_preference if request.user.is_authenticated else 'en', # Keep user's language preference
        'user_timezone_preference': request.user.timezone_preference if request.user.is_authenticated else 'UTC', # Keep user's timezone preference
        'user_date_format_preference': request.user.date_format_preference if request.user.is_authenticated else 'Y-m-d', # Keep user's date format preference
    }
    return render(request, 'adminportal/settings.html', context)

@user_passes_test(is_admin)
@require_POST
def set_active_ticket_profile(request, profile_id):
    if request.method == 'POST':
        try:
            # Get the profile to be activated
            profile_to_activate = get_object_or_404(TicketConfigurationProfile, id=profile_id)

            # Deactivate all other profiles first
            TicketConfigurationProfile.objects.exclude(id=profile_id).update(is_active=False)
            
            # Set the selected profile as active, bypassing full validation
            profile_to_activate.is_active = True
            profile_to_activate.save(update_fields=['is_active'])

            # Update SystemSetting with values from the activated profile
            system_settings_instance, created = SystemSetting.objects.get_or_create(pk=1)
            system_settings_instance.default_ticket_priority = profile_to_activate.default_priority
            system_settings_instance.default_ticket_status = profile_to_activate.default_status
            system_settings_instance.pending_color = profile_to_activate.pending_color
            system_settings_instance.pending_approval_color = profile_to_activate.pending_approval_color
            system_settings_instance.completed_color = profile_to_activate.completed_color
            system_settings_instance.rejected_color = profile_to_activate.rejected_color
            system_settings_instance.high_priority_color = profile_to_activate.high_priority_color
            system_settings_instance.medium_priority_color = profile_to_activate.medium_priority_color
            system_settings_instance.low_priority_color = profile_to_activate.low_priority_color
            system_settings_instance.save()
            
            messages.success(request, f"Ticket configuration profile '{profile_to_activate.name}' set as active and applied system-wide.")
        except Exception as e:
            messages.error(request, f"Error setting active profile: {e}")
    return redirect('{}#ticket-configuration'.format(reverse('adminportal:settings')))

@user_passes_test(is_admin)
@require_POST
def delete_ticket_profile(request, profile_id):
    if request.method == 'POST':
        try:
            profile = get_object_or_404(TicketConfigurationProfile, id=profile_id)
            profile_name = profile.name
            profile.delete()
            messages.success(request, f"Ticket configuration profile '{profile_name}' deleted successfully.")
        except Exception as e:
            messages.error(request, f"Error deleting profile: {e}")
    return redirect('{}#ticket-configuration'.format(reverse('adminportal:settings')))

@user_passes_test(is_admin)
@require_POST
def bulk_delete_tickets(request):
    """
    Handle bulk deletion of selected tickets.
    Expects a list of ticket IDs in the request body as JSON.
    """
    try:
        data = json.loads(request.body)
        ticket_ids = data.get('ticket_ids', [])

        if not ticket_ids:
            return JsonResponse({'success': False, 'message': 'No tickets selected for deletion.'}, status=400)
        
        # Convert string IDs to integers and validate
        valid_ids = []
        for ticket_id in ticket_ids:
            try:
                valid_ids.append(int(ticket_id))
            except ValueError:
                # Log or handle invalid ID format, but continue processing others
                print(f"Warning: Invalid ticket ID format encountered: {ticket_id}")
                continue
        
        if not valid_ids:
            return JsonResponse({'success': False, 'message': 'Invalid ticket IDs provided.'}, status=400)
        
        tickets_to_delete = Ticket.objects.filter(id__in=valid_ids)
        deleted_count = tickets_to_delete.count()
        
        if deleted_count == 0:
            return JsonResponse({'success': False, 'message': 'No valid tickets found to delete.'}, status=404)
        else:
            tickets_to_delete.delete()
            return JsonResponse({'success': True, 'message': f'Successfully deleted {deleted_count} ticket(s).'})
            
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'An error occurred while deleting tickets: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

@user_passes_test(is_admin)
def notifications_view(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'adminportal/notifications.html', {'notifications': notifications})

@user_passes_test(is_admin)
def messages_view(request):
    from core.models import MessageThread, Message
    threads = MessageThread.objects.filter(participants=request.user)
    sent_messages = Message.objects.filter(sender=request.user, thread__isnull=False).order_by('-created_at')
    received_messages = Message.objects.filter(thread__in=threads, thread__isnull=False).exclude(sender=request.user).order_by('-created_at')
    all_messages = Message.objects.filter(thread__in=threads, thread__isnull=False).order_by('-created_at')
    return render(request, 'adminportal/messages.html', {
        'threads': threads,
        'sent_messages': sent_messages,
        'received_messages': received_messages,
        'all_messages': all_messages,
    })

@user_passes_test(is_admin)
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect('adminportal:notifications')

@user_passes_test(is_admin)
@require_POST
def mark_all_messages_read(request):
    from core.models import MessageThread, Message
    threads = MessageThread.objects.filter(participants=request.user)
    Message.objects.filter(thread__in=threads, is_read=False).update(is_read=True)
    return redirect('adminportal:messages')

@user_passes_test(is_admin)
@require_POST
def delete_all_notifications(request):
    Notification.objects.filter(user=request.user).delete()
    return redirect('adminportal:notifications')

@user_passes_test(is_admin)
@require_POST
def delete_selected_messages(request):
    from core.models import Message
    ids = request.POST.getlist('selected_messages')
    if ids:
        Message.objects.filter(id__in=ids).delete()
    return redirect('adminportal:messages')

@user_passes_test(is_admin)
def compose_message(request):
    from core.models import MessageThread, Message
    if request.method == 'POST':
        recipient_id = request.POST.get('recipient')
        content = request.POST.get('content')
        if recipient_id and content:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            recipient = User.objects.get(id=recipient_id)
            thread, created = MessageThread.objects.get_or_create()
            thread.participants.add(request.user, recipient)
            Message.objects.create(thread=thread, sender=request.user, content=content)
            return redirect('adminportal:messages')
    from django.contrib.auth import get_user_model
    User = get_user_model()
    employees = User.objects.filter(role='employee').exclude(id=request.user.id)
    return render(request, 'adminportal/compose_message.html', {'employees': employees})

@user_passes_test(is_admin)
def message_thread(request, thread_id):
    from core.models import MessageThread, Message
    thread = MessageThread.objects.get(id=thread_id)
    messages = Message.objects.filter(thread=thread).order_by('created_at')
    participants = thread.participants.exclude(id=request.user.id)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(thread=thread, sender=request.user, content=content)
            return redirect('adminportal:message_thread', thread_id=thread.id)
    if request.GET.get('modal') == '1':
        from django.template.loader import render_to_string
        html = render_to_string('adminportal/message_thread_modal.html', {
            'thread': thread,
            'messages': messages,
            'participants': participants,
            'request': request,
        })
        from django.http import HttpResponse
        return HttpResponse(html)
    return render(request, 'adminportal/message_thread.html', {
        'thread': thread,
        'messages': messages,
        'participants': participants,
    })

@user_passes_test(is_admin)
@require_POST
def mark_notification_read(request, notification_id):
    from core.models import Notification
    notif = Notification.objects.get(id=notification_id, user=request.user)
    notif.is_read = True
    notif.save()
    return redirect('adminportal:notifications')

@user_passes_test(is_admin)
@require_POST
def mark_notification_read_ajax(request, notification_id):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            notif = Notification.objects.get(id=notification_id, user=request.user)
            notif.is_read = True
            notif.save()
            return JsonResponse({'success': True, 'message': 'Notification marked as read.'})
        except Notification.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Notification not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method or not an AJAX request.'}, status=400)

@user_passes_test(is_admin)
@require_POST
def delete_notification(request, notification_id):
    from core.models import Notification
    notif = Notification.objects.get(id=notification_id, user=request.user)
    notif.delete()
    return redirect('adminportal:notifications')


from django.utils.dateparse import parse_date

@user_passes_test(is_admin)
def comments_view(request):
    query = request.GET.get('q', '').strip()
    per_page = request.GET.get('per_page', 10)
    
    # Get filter parameters
    filter_author = request.GET.get('author', '').strip()
    filter_ticket_id = request.GET.get('ticket_id', '').strip()
    filter_start_date_str = request.GET.get('start_date', '').strip()
    filter_end_date_str = request.GET.get('end_date', '').strip()
    filter_status = request.GET.get('status', '').strip() # 'visible' or 'hidden'

    all_comments_list = Comment.objects.select_related('ticket', 'user', 'parent_comment').annotate(
        is_bookmarked_by_user=Count(Case(When(bookmarked_by=request.user, then=1), output_field=IntegerField())),
        is_liked_by_user=Count(Case(When(likes=request.user, then=1), output_field=IntegerField()))
    ).order_by('-created_at')
    
    # Apply search query
    if query:
        all_comments_list = all_comments_list.filter(
            Q(content__icontains=query) |
            Q(ticket__title__icontains=query) |
            Q(user__username__icontains=query)
        )
    
    # Apply new filters
    if filter_author:
        all_comments_list = all_comments_list.filter(user__username__icontains=filter_author)
    
    if filter_ticket_id:
        try:
            ticket_id_int = int(filter_ticket_id)
            all_comments_list = all_comments_list.filter(ticket__id=ticket_id_int)
        except ValueError:
            # Handle invalid ticket ID gracefully, e.g., return empty queryset or show error
            all_comments_list = all_comments_list.none() # No comments if ticket_id is invalid

    if filter_start_date_str:
        filter_start_date = parse_date(filter_start_date_str)
        if filter_start_date:
            all_comments_list = all_comments_list.filter(created_at__date__gte=filter_start_date)
    
    if filter_end_date_str:
        filter_end_date = parse_date(filter_end_date_str)
        if filter_end_date:
            all_comments_list = all_comments_list.filter(created_at__date__lte=filter_end_date)

    if filter_status:
        if filter_status == 'visible':
            all_comments_list = all_comments_list.filter(is_public=True)
        elif filter_status == 'hidden':
            all_comments_list = all_comments_list.filter(is_public=False)

    # Re-fetch counts after applying all filters to all_comments_list
    # Note: Bookmarked, Liked, Pinned counts should reflect the *filtered* all_comments_list
    # if the intention is for filters to apply across all tabs.
    # If they should be independent, then apply filters to each list separately.
    # For now, assuming filters apply to the 'All Comments' tab, and other tabs are distinct.
    # If the user wants filters to apply to all tabs, we'd need to apply the filters to each list.
    
    # For simplicity, let's assume the filters primarily affect the 'All Comments' tab,
    # and the counts for other tabs remain based on their specific criteria.
    # If the user wants filters to apply to all tabs, the logic below needs to be duplicated for each list.
    
    # For now, let's apply the search query to all lists, but the new filters only to all_comments_list
    bookmarked_comments_list = Comment.objects.filter(bookmarked_by=request.user).select_related('ticket', 'user', 'parent_comment').annotate(
        is_bookmarked_by_user=Count(Case(When(bookmarked_by=request.user, then=1), output_field=IntegerField())),
        is_liked_by_user=Count(Case(When(likes=request.user, then=1), output_field=IntegerField()))
    ).order_by('-created_at')
    liked_comments_list = Comment.objects.filter(likes=request.user).select_related('ticket', 'user', 'parent_comment').annotate(
        is_bookmarked_by_user=Count(Case(When(bookmarked_by=request.user, then=1), output_field=IntegerField())),
        is_liked_by_user=Count(Case(When(likes=request.user, then=1), output_field=IntegerField()))
    ).order_by('-created_at')
    pinned_comments_list = Comment.objects.filter(is_pinned=True).select_related('ticket', 'user', 'parent_comment').annotate(
        is_bookmarked_by_user=Count(Case(When(bookmarked_by=request.user, then=1), output_field=IntegerField())),
        is_liked_by_user=Count(Case(When(likes=request.user, then=1), output_field=IntegerField()))
    ).order_by('-created_at')

    if query:
        bookmarked_comments_list = bookmarked_comments_list.filter(
            Q(content__icontains=query) | Q(ticket__title__icontains=query) | Q(user__username__icontains=query)
        )
        liked_comments_list = liked_comments_list.filter(
            Q(content__icontains=query) | Q(ticket__title__icontains=query) | Q(user__username__icontains=query)
        )
        pinned_comments_list = pinned_comments_list.filter(
            Q(content__icontains=query) | Q(ticket__title__icontains=query) | Q(user__username__icontains=query)
        )

    all_comments_paginator = Paginator(all_comments_list, per_page)
    bookmarked_comments_paginator = Paginator(bookmarked_comments_list, per_page)
    liked_comments_paginator = Paginator(liked_comments_list, per_page)
    pinned_comments_paginator = Paginator(pinned_comments_list, per_page)

    page = request.GET.get('page', 1)
    tab = request.GET.get('tab', 'all-comments') # Get current tab to paginate correctly

    try:
        if tab == 'all-comments':
            comments = all_comments_paginator.page(page)
        elif tab == 'bookmarks':
            comments = bookmarked_comments_paginator.page(page)
        elif tab == 'liked':
            comments = liked_comments_paginator.page(page)
        elif tab == 'pinned':
            comments = pinned_comments_paginator.page(page)
        else:
            comments = all_comments_paginator.page(page) # Default to all comments
    except PageNotAnInteger:
        comments = all_comments_paginator.page(1)
    except EmptyPage:
        comments = all_comments_paginator.page(all_comments_paginator.num_pages)

    context = {
        'comments': comments, # This will be the paginated object for the active tab
        'all_comments_count': all_comments_list.count(),
        'bookmarked_comments_count': bookmarked_comments_list.count(),
        'liked_comments_count': liked_comments_list.count(),
        'pinned_comments_count': pinned_comments_list.count(),
        'search_query': query,
        'per_page': int(per_page),
        'current_tab': tab, # Pass current tab to template for active state
        'filter_author': filter_author,
        'filter_ticket_id': filter_ticket_id,
        'filter_start_date': filter_start_date_str,
        'filter_end_date': filter_end_date_str,
        'filter_status': filter_status,
    }
    return render(request, 'adminportal/comments.html', context)

from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
import json, re

@user_passes_test(is_admin)
@require_POST
def add_comment_ajax(request):
    if request.headers.get('X-Requested-With') != 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

    try:
        # Parse request body
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Invalid JSON.'}, status=400)

        ticket_id = data.get('ticket_id')
        content = data.get('content', "").strip()
        parent_comment_id = data.get('parent_comment_id')

        if not ticket_id or not content:
            return JsonResponse({'success': False, 'message': 'Missing ticket ID or content.'}, status=400)

        # Default is_public from system settings
        system_settings = SystemSetting.objects.first()
        default_is_public = getattr(system_settings, 'comments_public_by_default', True)
        is_public = data.get('is_public', default_is_public)

        ticket = get_object_or_404(Ticket, id=ticket_id)
        parent_comment = None
        if parent_comment_id:
            parent_comment = get_object_or_404(Comment, id=parent_comment_id)

        # Handle mentions *before* saving
        mention_pattern = r'@\[(\d+):([^\]]+)\]'
        mentioned_users = []
        for match in re.finditer(mention_pattern, content):
            user_id, username = match.groups()
            try:
                mentioned_user = User.objects.get(id=user_id, username=username)
                mentioned_users.append(mentioned_user)
                # Replace the custom mention format with @username
                content = content.replace(match.group(0), f"@{username}")
            except User.DoesNotExist:
                continue

        # Create comment with cleaned content
        comment = Comment.objects.create(
            ticket=ticket,
            content=content,
            parent_comment=parent_comment,
            user=request.user,
            is_public=is_public
        )

        # Notify mentioned users
        for mentioned_user in mentioned_users:
            Notification.objects.create(
                user=mentioned_user,
                content=f"You were mentioned in a comment on ticket #{ticket.id}: '{ticket.title}' by {request.user.username}.",
                url=reverse('employeeportal:ticket_detail_page', args=[ticket.id]),
                target_id=ticket.id,
                target_type='ticket'
            )

        return JsonResponse({'success': True, 'message': 'Comment added successfully!'})

    except Exception as e:
        # Print traceback in console for debugging
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'message': f'Unexpected error: {str(e)}'}, status=500)


@user_passes_test(is_admin)
@require_POST
def toggle_pin_comment_ajax(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            comment_id = data.get('comment_id')
            is_pinned = data.get('is_pinned') # This will be a boolean

            comment = get_object_or_404(Comment, id=comment_id)
            comment.is_pinned = is_pinned
            comment.save()

            # Re-fetch comments for the ticket with the correct ordering
            ticket = comment.ticket
            comments = ticket.comments.all().order_by('-is_pinned', '-created_at')
            system_settings = SystemSetting.objects.get_or_create(pk=1)[0]

            # Render the updated comments partial
            updated_comments_html = render_to_string(
                'partials/comments.html',
                {
                    'ticket_id': ticket.id,
                    'comments': comments,
                    'system_settings': system_settings,
                    'request': request # Pass request to context for template logic (e.g., request.user)
                },
                request=request # Important for context processors and request-dependent template tags
            )
            
            messages.success(request, f"Comment {'pinned' if is_pinned else 'unpinned'} successfully!")
            return JsonResponse({'success': True, 'updated_comments_html': updated_comments_html})

        except json.JSONDecodeError:
            messages.error(request, "Invalid JSON format.")
            return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
        except Comment.DoesNotExist:
            messages.error(request, "Comment not found.")
            return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    messages.error(request, "Invalid request method or not an AJAX request.")
    return JsonResponse({'success': False, 'message': 'Invalid request method or not an AJAX request.'}, status=400)

@user_passes_test(is_admin)
@require_POST
def toggle_bookmark_comment(request, comment_id):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            comment = get_object_or_404(Comment, id=comment_id)
            user = request.user

            if user in comment.bookmarked_by.all():
                comment.bookmarked_by.remove(user)
                bookmarked = False
            else:
                comment.bookmarked_by.add(user)
                bookmarked = True
            
            return JsonResponse({'success': True, 'bookmarked': bookmarked})

        except Comment.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method or not an AJAX request.'}, status=400)

@user_passes_test(is_admin)
@require_POST
def toggle_like_comment(request, comment_id):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            comment = get_object_or_404(Comment, id=comment_id)
            user = request.user

            if user in comment.likes.all():
                comment.likes.remove(user)
                liked = False
            else:
                comment.likes.add(user)
                liked = True
            
            return JsonResponse({'success': True, 'liked': liked, 'likes_count': comment.likes.count()})

        except Comment.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method or not an AJAX request.'}, status=400)

@user_passes_test(is_admin)
@require_POST
def bulk_delete_comments(request):
    """
    Handle bulk deletion of selected comments.
    Expects a list of comment IDs in the request body as JSON.
    """
    try:
        data = json.loads(request.body)
        comment_ids = data.get('comment_ids', [])

        if not comment_ids:
            return JsonResponse({'success': False, 'message': 'No comments selected for deletion.'}, status=400)
        
        valid_ids = []
        for comment_id in comment_ids:
            try:
                valid_ids.append(int(comment_id))
            except ValueError:
                print(f"Warning: Invalid comment ID format encountered: {comment_id}")
                continue
        
        if not valid_ids:
            return JsonResponse({'success': False, 'message': 'Invalid comment IDs provided.'}, status=400)
        
        comments_to_delete = Comment.objects.filter(id__in=valid_ids)
        deleted_count = comments_to_delete.count()
        
        if deleted_count == 0:
            return JsonResponse({'success': False, 'message': 'No valid comments found to delete.'}, status=404)
        else:
            comments_to_delete.delete()
            return JsonResponse({'success': True, 'message': f'Successfully deleted {deleted_count} comment(s).'})
            
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'An error occurred while deleting comments: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)


@user_passes_test(is_admin)
@require_POST
def bulk_pin_comments(request):
    """
    Handle bulk pinning of selected comments.
    Expects a list of comment IDs in the request body as JSON.
    """
    try:
        data = json.loads(request.body)
        comment_ids = data.get('comment_ids', [])

        if not comment_ids:
            return JsonResponse({'success': False, 'message': 'No comments selected.'}, status=400)
        
        updated_count = Comment.objects.filter(id__in=comment_ids).update(is_pinned=True)
        return JsonResponse({'success': True, 'message': f'Successfully pinned {updated_count} comment(s).'})
            
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

@user_passes_test(is_admin)
@require_POST
def bulk_unpin_comments(request):
    """
    Handle bulk unpinning of selected comments.
    Expects a list of comment IDs in the request body as JSON.
    """
    try:
        data = json.loads(request.body)
        comment_ids = data.get('comment_ids', [])

        if not comment_ids:
            return JsonResponse({'success': False, 'message': 'No comments selected.'}, status=400)
        
        updated_count = Comment.objects.filter(id__in=comment_ids).update(is_pinned=False)
        return JsonResponse({'success': True, 'message': f'Successfully unpinned {updated_count} comment(s).'})
            
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

@user_passes_test(is_admin)
@require_POST
def delete_comment_ajax(request, comment_id):
    if request.headers.get('X-Requested-With') != 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
    
    try:
        comment = get_object_or_404(Comment, id=comment_id)
        comment.delete()
        return JsonResponse({'success': True, 'message': 'Comment deleted successfully!'})
    except Comment.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Comment not found.'}, status=404)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'message': f'An error occurred: {str(e)}'}, status=500)


def get_users_json(request):
    query = request.GET.get('q', '').strip()
    users = User.objects.all()
    if query:
        users = users.filter(Q(username__icontains=query) | Q(email__icontains=query))
    return JsonResponse(list(users.values('id', 'username', 'role')), safe=False)

@login_required
def get_mentionable_users_json(request):
    query = request.GET.get('q', '').strip()
    ticket_id = request.GET.get('ticket_id') # Optional: for client-specific mentions
    
    system_settings = SystemSetting.objects.get_or_create(pk=1)[0]
    # Ensure the system settings are fresh from the database
    system_settings.refresh_from_db() 
    mentionable_users_queryset = User.objects.none() # Start with an empty queryset

    current_user_role = request.user.role

    if current_user_role == 'admin':
        if system_settings.mention_clients:
            # Admins can mention clients (who are also Users with role 'client')
            mentionable_users_queryset |= User.objects.filter(role='client')
        if system_settings.mention_employees:
            mentionable_users_queryset |= User.objects.filter(role='employee')
        if system_settings.mention_admins:
            mentionable_users_queryset |= User.objects.filter(role='admin')
    elif current_user_role == 'employee':
        if system_settings.mention_employees:
            # Employees can mention other employees
            mentionable_users_queryset |= User.objects.filter(role='employee')
        if system_settings.mention_admins:
            # Employees can mention admins
            mentionable_users_queryset |= User.objects.filter(role='admin')
    elif current_user_role == 'client':
        if system_settings.mention_employees and ticket_id:
            try:
                ticket = Ticket.objects.get(id=ticket_id)
                if ticket.technician:
                    # Clients can only mention the assigned technician for that ticket
                    mentionable_users_queryset |= User.objects.filter(id=ticket.technician.id)
            except Ticket.DoesNotExist:
                pass # No technician to mention if ticket doesn't exist or no technician assigned

    # Apply search query to the combined queryset
    if query:
        mentionable_users_queryset = mentionable_users_queryset.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        )
    
    # Ensure unique users and exclude the current user from suggestions
    mentionable_users_queryset = mentionable_users_queryset.distinct().exclude(id=request.user.id)

    # Format the results
    results = list(mentionable_users_queryset.values('id', 'username', 'role'))
    return JsonResponse(results, safe=False)

@user_passes_test(is_admin)
def comment_search_suggestions(request):
    query = request.GET.get('q', '').strip()
    suggestions = []
    if query:
        # Search for comments where content, ticket title, or user username contains the query
        comments = Comment.objects.filter(
            Q(content__icontains=query) |
            Q(ticket__title__icontains=query) |
            Q(user__username__icontains=query)
        ).values_list('content', flat=True).distinct()[:10] # Limit to 10 suggestions
        
        # Add ticket titles and usernames as suggestions if they match
        ticket_titles = Ticket.objects.filter(title__icontains=query).values_list('title', flat=True).distinct()[:5]
        user_usernames = User.objects.filter(username__icontains=query).values_list('username', flat=True).distinct()[:5]

        suggestions = list(comments) + list(ticket_titles) + list(user_usernames)
        suggestions = sorted(list(set(suggestions)), key=lambda x: x.lower()) # Remove duplicates and sort

    return JsonResponse({'suggestions': suggestions})

@user_passes_test(is_admin)
@require_POST
def share_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    share_with = request.POST.get('share_with')
    # Here you would add the logic to handle the sharing of the comment
    # For example, you could create a notification for the mentioned user
    messages.success(request, f"Comment shared with {share_with}.")
    return redirect('adminportal:review_ticket', ticket_id=comment.ticket.id)


# Reports Views
@user_passes_test(is_admin)
@login_required
def reports_overview(request):
    # Overview Cards Data
    total_users = User.objects.count()
    total_clients = Client.objects.count()
    active_tickets = Ticket.objects.exclude(status__in=['completed', 'rejected']).count()
    
    # Calculate average resolution time
    # Only consider tickets that have been resolved (status='completed') and have a resolved_at timestamp
    resolved_tickets = Ticket.objects.filter(status='completed', resolved_at__isnull=False)
    
    avg_resolution_time = resolved_tickets.annotate(
        resolution_duration=ExpressionWrapper(F('resolved_at') - F('created_at'), output_field=DurationField())
    ).aggregate(avg_time=Avg('resolution_duration'))['avg_time']

    avg_resolution_days = None
    if avg_resolution_time:
        avg_resolution_days = round(avg_resolution_time.total_seconds() / (24 * 3600), 2)

    # Ticket Trends Data (for chart - placeholder for now, will need actual data processing)
    # Aggregate monthly ticket data for trends chart
    # This is a simplified aggregation. For real-world, consider more robust time-series aggregation.
    current_year = timezone.now().year
    
    tickets_created_monthly = Ticket.objects.filter(
        created_at__year=current_year
    ).annotate(month=ExtractMonth('created_at')).values('month').annotate(count=Count('id')).order_by('month')

    tickets_completed_monthly = Ticket.objects.filter(
        status='completed',
        resolved_at__year=current_year
    ).annotate(month=ExtractMonth('resolved_at')).values('month').annotate(count=Count('id')).order_by('month')

    # Prepare data for JavaScript chart
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    tickets_created_counts = [0] * 12
    tickets_completed_counts = [0] * 12

    for data in tickets_created_monthly:
        month_index = int(data['month']) - 1
        tickets_created_counts[month_index] = data['count']

    for data in tickets_completed_monthly:
        month_index = int(data['month']) - 1
        tickets_completed_counts[month_index] = data['count']

    ticket_trends_data = {
        'labels': months,
        'tickets_created': tickets_created_counts,
        'tickets_completed': tickets_completed_counts, # Changed from tickets_resolved
    }

    # Employee, Client, Ticket Distribution Data (for pie/doughnut charts)
    employee_status_distribution = User.objects.filter(role='employee').values('status').annotate(count=Count('status'))
    client_status_distribution = Client.objects.values('status').annotate(count=Count('status'))
    ticket_status_distribution = Ticket.objects.values('status').annotate(count=Count('status'))

    # Recent Activities
    recent_activities = Notification.objects.filter(user=request.user).order_by('-created_at')[:5] # Or fetch from a more general activity log

    context = {
        'page_title': 'Reports Overview',
        'total_users': total_users,
        'total_clients': total_clients,
        'active_tickets': active_tickets,
        'avg_resolution_days': avg_resolution_days,
        'ticket_trends_data': json.dumps(ticket_trends_data), # Convert to JSON for JS
        'employee_status_distribution': json.dumps(list(employee_status_distribution)),
        'client_status_distribution': json.dumps(list(client_status_distribution)),
        'ticket_status_distribution': json.dumps(list(ticket_status_distribution)),
        'recent_activities': recent_activities,
    }
    return render(request, 'adminportal/reports_overview.html', context)

@user_passes_test(is_admin)
@login_required
def reports_users(request):
    system_settings = SystemSetting.objects.first()
    
    # Overview Cards Data
    total_users = User.objects.count()
    
    # Active Users (e.g., logged in within the last 30 days)
    thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
    active_users = User.objects.filter(last_login__gte=thirty_days_ago).count()

    # New Users This Month
    current_month = timezone.now().month
    current_year = timezone.now().year
    new_users_this_month = User.objects.filter(
        date_joined__month=current_month,
        date_joined__year=current_year
    ).count()

    # User Status Distribution
    user_status_distribution_queryset = User.objects.values('status').annotate(count=Count('status'))
    user_status_distribution = {item['status']: item['count'] for item in user_status_distribution_queryset}

    # User Registration Trends Data (for chart)
    user_registration_monthly = User.objects.filter(
        date_joined__year=current_year
    ).annotate(month=ExtractMonth('date_joined')).values('month').annotate(count=Count('id')).order_by('month')

    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    new_users_counts = [0] * 12
    for data in user_registration_monthly:
        month_index = int(data['month']) - 1
        new_users_counts[month_index] = data['count']

    # New Clients This Month
    new_clients_this_month = Client.objects.filter(
        created_at__month=current_month,
        created_at__year=current_year
    ).count()

    # Client Registration Trends Data (for chart)
    client_registration_monthly = Client.objects.filter(
        created_at__year=current_year
    ).annotate(month=ExtractMonth('created_at')).values('month').annotate(count=Count('id')).order_by('month')

    new_clients_counts = [0] * 12
    for data in client_registration_monthly:
        month_index = int(data['month']) - 1
        new_clients_counts[month_index] = data['count']

    user_registration_trends_data = {
        'labels': months,
        'new_users': new_users_counts,
        'new_clients': new_clients_counts,
    }

    # User Role Distribution Data (for chart)
    user_role_distribution_queryset = User.objects.values('role').annotate(count=Count('role'))
    user_role_labels = [item['role'].capitalize() for item in user_role_distribution_queryset]
    user_role_counts = [item['count'] for item in user_role_distribution_queryset]
    # Assign some default colors or fetch from a predefined palette
    role_colors = ['#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b', '#858796'] # Example colors
    user_role_distribution_data = {
        'labels': user_role_labels,
        'counts': user_role_counts,
        'colors': role_colors[:len(user_role_labels)], # Use enough colors for the roles
    }

    # All Users for the table
    users = User.objects.all().order_by('-date_joined')

    context = {
        'page_title': 'User Reports',
        'total_users': total_users,
        'active_users': active_users,
        'new_users_this_month': new_users_this_month,
        'user_status_distribution': user_status_distribution, # Pass as dict for card display
        'user_registration_trends_data': json.dumps(user_registration_trends_data),
        'user_role_distribution_data': json.dumps(user_role_distribution_data),
        'users': users,
    }
    return render(request, 'adminportal/reports_users.html', context)

@user_passes_test(is_admin)
@login_required
def reports_tickets(request):
    system_settings = SystemSetting.objects.first()

    # Overview Cards Data
    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.exclude(status__in=['completed', 'rejected']).count()
    completed_tickets = Ticket.objects.filter(status='completed').count()

    # Calculate average resolution time
    resolved_tickets = Ticket.objects.filter(status='completed', resolved_at__isnull=False)
    avg_resolution_time = resolved_tickets.annotate(
        resolution_duration=ExpressionWrapper(F('resolved_at') - F('created_at'), output_field=DurationField())
    ).aggregate(avg_time=Avg('resolution_duration'))['avg_time']

    avg_resolution_days = None
    if avg_resolution_time:
        avg_resolution_days = round(avg_resolution_time.total_seconds() / (24 * 3600), 2)

    # Ticket Creation Trends Data (for chart)
    current_year = timezone.now().year
    ticket_creation_monthly = Ticket.objects.filter(
        created_at__year=current_year
    ).annotate(month=ExtractMonth('created_at')).values('month').annotate(count=Count('id')).order_by('month')

    tickets_resolved_monthly = Ticket.objects.filter(
        status='completed',
        resolved_at__year=current_year
    ).annotate(month=ExtractMonth('resolved_at')).values('month').annotate(count=Count('id')).order_by('month')

    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    new_tickets_counts = [0] * 12
    tickets_resolved_counts = [0] * 12

    for data in ticket_creation_monthly:
        month_index = int(data['month']) - 1
        new_tickets_counts[month_index] = data['count']

    for data in tickets_resolved_monthly:
        month_index = int(data['month']) - 1
        tickets_resolved_counts[month_index] = data['count']

    ticket_creation_trends_data = {
        'labels': months,
        'new_tickets': new_tickets_counts,
        'tickets_resolved': tickets_resolved_counts,
    }

    # Ticket Status Distribution Data (for chart)
    ticket_status_distribution_queryset = Ticket.objects.values('status').annotate(count=Count('status'))
    ticket_status_labels = [item['status'].replace('_', ' ').title() for item in ticket_status_distribution_queryset]
    ticket_status_counts = [item['count'] for item in ticket_status_distribution_queryset]
    status_colors = {
        'pending': '#f6c23e',
        'pending_approval': '#36b9cc',
        'completed': '#1cc88a',
        'rejected': '#e74a3b',
        'default': '#858796'
    }
    # Retrieve the active ticket configuration profile
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()

    # Ensure the list comprehension correctly maps colors based on status
    ticket_status_colors = [
        (active_ticket_profile.pending_color if active_ticket_profile else status_colors['pending']) if item['status'] == 'pending' else
        (active_ticket_profile.pending_approval_color if active_ticket_profile else status_colors['pending_approval']) if item['status'] == 'pending_approval' else
        (active_ticket_profile.completed_color if active_ticket_profile else status_colors['completed']) if item['status'] == 'completed' else
        (active_ticket_profile.rejected_color if active_ticket_profile else status_colors['rejected']) if item['status'] == 'rejected' else
        status_colors['default']
        for item in ticket_status_distribution_queryset
    ]
    ticket_status_distribution_data = {
        'labels': ticket_status_labels,
        'counts': ticket_status_counts,
        'colors': ticket_status_colors,
    }

    # Ticket Priority Distribution Data (for chart)
    ticket_priority_distribution_queryset = Ticket.objects.values('priority').annotate(count=Count('priority'))
    ticket_priority_labels = [item['priority'].capitalize() for item in ticket_priority_distribution_queryset]
    ticket_priority_counts = [item['count'] for item in ticket_priority_distribution_queryset]
    priority_colors = {
        'high': '#e74a3b',
        'medium': '#f6c23e',
        'low': '#1cc88a',
        'default': '#858796'
    }
    ticket_priority_colors = [
        (active_ticket_profile.high_priority_color if active_ticket_profile else priority_colors['high']) if item['priority'] == 'high' else
        (active_ticket_profile.medium_priority_color if active_ticket_profile else priority_colors['medium']) if item['priority'] == 'medium' else
        (active_ticket_profile.low_priority_color if active_ticket_profile else priority_colors['low']) if item['priority'] == 'low' else
        priority_colors['default']
        for item in ticket_priority_distribution_queryset
    ]
    ticket_priority_distribution_data = {
        'labels': ticket_priority_labels,
        'counts': ticket_priority_counts,
        'colors': ticket_priority_colors,
    }

    # Tickets by Assignee Data (for chart)
    tickets_by_assignee_queryset = User.objects.filter(
        role='employee'
    ).annotate(
        assigned_ticket_count=Count('assigned_tickets')
    ).order_by('-assigned_ticket_count')[:5] # Top 5 assignees

    tickets_by_assignee_labels = [user.username for user in tickets_by_assignee_queryset]
    tickets_by_assignee_counts = [user.assigned_ticket_count for user in tickets_by_assignee_queryset]
    tickets_by_assignee_data = {
        'labels': tickets_by_assignee_labels,
        'counts': tickets_by_assignee_counts,
    }

    # All Tickets for the table
    tickets = Ticket.objects.select_related('client', 'technician').order_by('-created_at')

    context = {
        'page_title': 'Ticket Reports',
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'completed_tickets': completed_tickets,
        'avg_resolution_days': avg_resolution_days,
        'ticket_creation_trends_data': json.dumps(ticket_creation_trends_data),
        'ticket_status_distribution_data': json.dumps(ticket_status_distribution_data),
        'ticket_priority_distribution_data': json.dumps(ticket_priority_distribution_data),
        'tickets_by_assignee_data': json.dumps(tickets_by_assignee_data),
        'tickets': tickets,
    }
    return render(request, 'adminportal/reports_tickets.html', context)

@user_passes_test(is_admin)
@login_required
def reports_clients(request):
    context = {
        'page_title': 'Client Reports',
    }
    return render(request, 'adminportal/reports_clients.html', context)

@user_passes_test(is_admin)
@login_required
@require_POST
def download_overview_report(request):
    report_format = request.POST.get('format')
    include_sections = request.POST.getlist('include_sections')

    # Fetch data needed for the report
    total_users = User.objects.count()
    total_clients = Client.objects.count()
    active_tickets = Ticket.objects.exclude(status__in=['completed', 'rejected']).count()
    
    resolved_tickets = Ticket.objects.filter(status='completed', resolved_at__isnull=False)
    avg_resolution_time = resolved_tickets.annotate(
        resolution_duration=ExpressionWrapper(F('resolved_at') - F('created_at'), output_field=DurationField())
    ).aggregate(avg_time=Avg('resolution_duration'))['avg_time']
    avg_resolution_days = round(avg_resolution_time.total_seconds() / (24 * 3600), 2) if avg_resolution_time else None

    current_year = timezone.now().year
    tickets_created_monthly = Ticket.objects.filter(
        created_at__year=current_year
    ).annotate(month=ExtractMonth('created_at')).values('month').annotate(count=Count('id')).order_by('month')
    tickets_completed_monthly = Ticket.objects.filter(
        status='completed',
        resolved_at__year=current_year
    ).annotate(month=ExtractMonth('resolved_at')).values('month').annotate(count=Count('id')).order_by('month')

    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    tickets_created_counts = [0] * 12
    tickets_completed_counts = [0] * 12
    for data in tickets_created_monthly:
        tickets_created_counts[int(data['month']) - 1] = data['count']
    for data in tickets_completed_monthly:
        tickets_completed_counts[int(data['month']) - 1] = data['count']
    ticket_trends_data = {
        'labels': months,
        'tickets_created': tickets_created_counts,
        'tickets_completed': tickets_completed_counts,
    }

    employee_status_distribution = User.objects.filter(role='employee').values('status').annotate(count=Count('status'))
    client_status_distribution = Client.objects.values('status').annotate(count=Count('status'))
    ticket_status_distribution = Ticket.objects.values('status').annotate(count=Count('status'))
    recent_activities = Notification.objects.filter(user=request.user).order_by('-created_at')[:5]

    if report_format == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="overview_report.csv"'
        writer = csv.writer(response)
        
        if 'overview_cards' in include_sections:
            writer.writerow(['Overview Report Summary'])
            writer.writerow(['Total Users', total_users])
            writer.writerow(['Total Clients', total_clients])
            writer.writerow(['Active Tickets', active_tickets])
            writer.writerow(['Avg. Resolution Time (Days)', avg_resolution_days if avg_resolution_days is not None else 'N/A'])
            writer.writerow([])

        if 'ticket_trends_chart' in include_sections:
            writer.writerow(['Ticket Trends (Monthly)'])
            writer.writerow(['Month', 'Tickets Created', 'Tickets Completed'])
            for i, month in enumerate(months):
                writer.writerow([month, tickets_created_counts[i], tickets_completed_counts[i]])
            writer.writerow([])

        if 'employee_distribution_chart' in include_sections:
            writer.writerow(['Employee Status Distribution'])
            writer.writerow(['Status', 'Count'])
            for item in employee_status_distribution:
                writer.writerow([item['status'].capitalize(), item['count']])
            writer.writerow([])

        if 'client_distribution_chart' in include_sections:
            writer.writerow(['Client Status Distribution'])
            writer.writerow(['Status', 'Count'])
            for item in client_status_distribution:
                writer.writerow([item['status'].capitalize(), item['count']])
            writer.writerow([])

        if 'ticket_status_distribution_chart' in include_sections:
            writer.writerow(['Ticket Status Distribution'])
            writer.writerow(['Status', 'Count'])
            for item in ticket_status_distribution:
                writer.writerow([item['status'].replace('_', ' ').title(), item['count']])
            writer.writerow([])

        if 'recent_activity' in include_sections:
            writer.writerow(['Recent Activity'])
            writer.writerow(['Content', 'URL', 'Created At'])
            for activity in recent_activities:
                writer.writerow([activity.content, activity.url, activity.created_at.strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])

        return response

    elif report_format == 'pdf':
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="overview_report.pdf"'

        template_path = 'adminportal/reports/overview_report_pdf_template.html' # Create this template
        context = {
            'page_title': 'Reports Overview',
            'include_overview_cards': 'overview_cards' in include_sections,
            'include_ticket_trends_chart': 'ticket_trends_chart' in include_sections,
            'include_employee_distribution_chart': 'employee_distribution_chart' in include_sections,
            'include_client_distribution_chart': 'client_distribution_chart' in include_sections,
            'include_ticket_status_distribution_chart': 'ticket_status_distribution_chart' in include_sections,
            'include_recent_activity': 'recent_activity' in include_sections,
            'total_users': total_users,
            'total_clients': total_clients,
            'active_tickets': active_tickets,
            'avg_resolution_days': avg_resolution_days,
            'ticket_trends_data': ticket_trends_data,
            'employee_status_distribution': list(employee_status_distribution),
            'client_status_distribution': list(client_status_distribution),
            'ticket_status_distribution': list(ticket_status_distribution),
            'recent_activities': recent_activities,
            'request': request,
        }
        html = render_to_string(template_path, context)

        result_file = BytesIO()
        pisa_status = pisa.CreatePDF(html, dest=result_file)
        if pisa_status.err:
            return HttpResponse('We had some errors <pre>' + html + '</pre>')
        return HttpResponse(result_file.getvalue(), content_type='application/pdf')

    return HttpResponseBadRequest("Invalid report format requested.")

@user_passes_test(is_admin)
@login_required
@require_POST
def download_user_report(request):
    report_format = request.POST.get('format')
    include_sections = request.POST.getlist('include_sections') # Get list of selected sections

    # Fetch data needed for the report
    total_users = User.objects.count()
    thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
    active_users = User.objects.filter(last_login__gte=thirty_days_ago).count()
    current_month = timezone.now().month
    current_year = timezone.now().year
    new_users_this_month = User.objects.filter(
        date_joined__month=current_month,
        date_joined__year=current_year
    ).count()
    user_status_distribution_queryset = User.objects.values('status').annotate(count=Count('status'))
    user_status_distribution = {item['status']: item['count'] for item in user_status_distribution_queryset}
    users_data = User.objects.all().order_by('-date_joined')

    if report_format == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="user_report.csv"'

        writer = csv.writer(response)
        
        if 'overview_cards' in include_sections:
            writer.writerow(['User Report Overview'])
            writer.writerow(['Total Users', total_users])
            writer.writerow(['Active Users (Last 30 Days)', active_users])
            writer.writerow(['New Users (This Month)', new_users_this_month])
            writer.writerow(['User Status Distribution (Active)', user_status_distribution.get('active', 0)])
            writer.writerow(['User Status Distribution (Inactive)', user_status_distribution.get('inactive', 0)])
            writer.writerow([]) # Blank line for separation

        if 'user_list_table' in include_sections:
            writer.writerow(['All Users'])
            writer.writerow(['ID', 'Username', 'Email', 'Role', 'Status', 'Last Login', 'Date Joined'])
            for user in users_data:
                writer.writerow([
                    user.id,
                    user.username,
                    user.email,
                    user.role,
                    user.status,
                    user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else 'N/A',
                    user.date_joined.strftime('%Y-%m-%d %H:%M:%S')
                ])
        return response

    elif report_format == 'pdf':
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="user_report.pdf"'

        template_path = 'adminportal/reports/user_report_pdf_template.html' # Create this template
        context = {
            'page_title': 'User Report',
            'include_overview_cards': 'overview_cards' in include_sections,
            'include_user_list_table': 'user_list_table' in include_sections,
            'total_users': total_users,
            'active_users': active_users,
            'new_users_this_month': new_users_this_month,
            'user_status_distribution': user_status_distribution,
            'users': users_data,
            'request': request, # Pass request for absolute URLs if needed in template
        }
        html = render_to_string(template_path, context)

        # Create a file-like object to write PDF data to
        result_file = BytesIO()

        # Convert HTML to PDF
        pisa_status = pisa.CreatePDF(
            html,                # the HTML to convert
            dest=result_file)    # file handle to receive result

        # If error, show error
        if pisa_status.err:
            return HttpResponse('We had some errors <pre>' + html + '</pre>')
        return HttpResponse(result_file.getvalue(), content_type='application/pdf')

    return HttpResponseBadRequest("Invalid report format requested.")

@user_passes_test(is_admin)
@login_required
@require_POST
def download_ticket_report(request):
    report_format = request.POST.get('format')
    include_sections = request.POST.getlist('include_sections')

    # Fetch data needed for the report
    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.exclude(status__in=['completed', 'rejected']).count()
    completed_tickets = Ticket.objects.filter(status='completed').count()

    resolved_tickets = Ticket.objects.filter(status='completed', resolved_at__isnull=False)
    avg_resolution_time = resolved_tickets.annotate(
        resolution_duration=ExpressionWrapper(F('resolved_at') - F('created_at'), output_field=DurationField())
    ).aggregate(avg_time=Avg('resolution_duration'))['avg_time']
    avg_resolution_days = round(avg_resolution_time.total_seconds() / (24 * 3600), 2) if avg_resolution_time else None

    tickets_data = Ticket.objects.select_related('client', 'technician').order_by('-created_at')

    if report_format == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="ticket_report.csv"'
        writer = csv.writer(response)

        if 'overview_cards' in include_sections:
            writer.writerow(['Ticket Report Overview'])
            writer.writerow(['Total Tickets', total_tickets])
            writer.writerow(['Open Tickets', open_tickets])
            writer.writerow(['Completed Tickets', completed_tickets])
            writer.writerow(['Avg. Resolution Time (Days)', avg_resolution_days if avg_resolution_days is not None else 'N/A'])
            writer.writerow([])

        if 'ticket_list_table' in include_sections:
            writer.writerow(['All Tickets'])
            writer.writerow(['ID', 'Title', 'Status', 'Priority', 'Client', 'Assigned To', 'Created At', 'Deadline', 'Resolved At'])
            for ticket in tickets_data:
                writer.writerow([
                    ticket.id,
                    ticket.title,
                    ticket.status.capitalize(),
                    ticket.priority.capitalize(),
                    ticket.client.name if ticket.client else 'N/A',
                    ticket.technician.username if ticket.technician else 'Unassigned',
                    ticket.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    ticket.deadline.strftime('%Y-%m-%d %H:%M:%S') if ticket.deadline else 'N/A',
                    ticket.resolved_at.strftime('%Y-%m-%d %H:%M:%S') if ticket.resolved_at else 'N/A',
                ])
        return response

    elif report_format == 'pdf':
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="ticket_report.pdf"'

        template_path = 'adminportal/reports/ticket_report_pdf_template.html' # Create this template
        context = {
            'page_title': 'Ticket Report',
            'include_overview_cards': 'overview_cards' in include_sections,
            'include_ticket_list_table': 'ticket_list_table' in include_sections,
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'completed_tickets': completed_tickets,
            'avg_resolution_days': avg_resolution_days,
            'tickets': tickets_data,
            'request': request,
        }
        html = render_to_string(template_path, context)

        result_file = BytesIO()
        pisa_status = pisa.CreatePDF(html, dest=result_file)
        if pisa_status.err:
            return HttpResponse('We had some errors <pre>' + html + '</pre>')
        return HttpResponse(result_file.getvalue(), content_type='application/pdf')

    return HttpResponseBadRequest("Invalid report format requested.")
