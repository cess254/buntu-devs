# core/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse # Import reverse
from .models import Ticket, Client, User, Notification
from core.utils.email_utils import send_notification_email
from core.utils.notification_utils import send_global_notification

@receiver(post_save, sender=Ticket)
def ticket_post_save(sender, instance, created, **kwargs):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    admins = User.objects.filter(role='admin')
    # New Ticket Created
    if created:
        send_global_notification(
            recipient_users=admins,
            subject=f"New Ticket Created: {instance.title}",
            content=f"A new ticket '{instance.title}' has been created.",
            url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
            ticket=instance,
            notification_type='new_ticket_created_admin'
        )
        if instance.technician:
            send_global_notification(
                recipient_users=[instance.technician],
                subject=f"New Ticket Assigned: {instance.title}",
                content=f"You have been assigned a new ticket: {instance.title}",
                url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                ticket=instance,
                notification_type='new_ticket_assigned'
            )
        send_global_notification(
            recipient_users=[instance.creator],
            subject=f"Ticket Created: {instance.title}",
            content=f"Your ticket '{instance.title}' has been successfully created.",
            url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
            ticket=instance,
            notification_type='new_ticket_created_employee'
        )
    # Ticket Updated: Status Change or Completion
    else:
        old_ticket = Ticket.objects.get(pk=instance.pk)
        
        # Notify creator about status change
        if old_ticket.status != instance.status:
            send_global_notification(
                recipient_users=[instance.creator],
                subject=f"Ticket Status Changed: {instance.title}",
                content=f"The status of your ticket '{instance.title}' has changed from {old_ticket.status} to {instance.status}.",
                url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                ticket=instance,
                notification_type='ticket_status_change'
            )

            # Notify technician if ticket is approved (status changed to 'completed')
            if instance.status == "completed" and old_ticket.status == "pending_approval" and instance.technician:
                send_global_notification(
                    recipient_users=[instance.technician],
                    subject=f"Ticket Approved: {instance.title}",
                    content=f"Your ticket '{instance.title}' has been approved by an admin.",
                    url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                    ticket=instance,
                    notification_type='ticket_status_change'
                )
            # Notify technician if ticket is rejected (status changed from 'pending_approval' to 'pending')
            elif instance.status == "pending" and old_ticket.status == "pending_approval" and instance.technician:
                send_global_notification(
                    recipient_users=[instance.technician],
                    subject=f"Ticket Rejected: {instance.title}",
                    content=f"Your ticket '{instance.title}' has been rejected by an admin and returned to pending.",
                    url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                    ticket=instance,
                    notification_type='ticket_status_change'
            )
            # Notify admins when a ticket is completed by an employee and is pending approval
            if instance.status == "pending_approval" and old_ticket.status != "pending_approval":
                send_global_notification(
                    recipient_users=admins,
                    subject=f"Ticket Pending Approval: {instance.title}",
                    content=f"Ticket '{instance.title}' has been completed by an employee and is pending your approval.",
                    url=f"/admin/tickets/{instance.id}/review/", # This one was already correct
                    ticket=instance,
                    notification_type='ticket_pending_approval_admin'
                )
        
        # Notify admins about approval/rejection (existing logic, moved for clarity)
        if instance.status == "completed" and old_ticket.status != "completed": # Only notify admins once on completion
            send_global_notification(
                recipient_users=admins,
                subject=f"Ticket Approved: {instance.title}",
                content=f"Ticket '{instance.title}' has been approved.",
                url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                ticket=instance,
                notification_type='ticket_approved_admin'
            )
        if instance.status == "pending" and old_ticket.status == "pending_approval": # Only notify admins on rejection
            send_global_notification(
                recipient_users=admins,
                subject=f"Ticket Rejected: {instance.title}",
                content=f"Ticket '{instance.title}' has been rejected.",
                url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                ticket=instance,
                notification_type='ticket_rejected_admin'
            )

        # Notify technicians about reassignment (existing logic)
        if old_ticket.technician != instance.technician:
            if instance.technician: # Notify new technician
                send_global_notification(
                    recipient_users=[instance.technician],
                    subject=f"Ticket Reassigned: {instance.title}",
                    content=f"Ticket '{instance.title}' has been reassigned to you.",
                    url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                    ticket=instance,
                    notification_type='new_ticket_assigned' # Reusing this type for reassignment
                )
            if old_ticket.technician: # Notify old technician
                send_global_notification(
                    recipient_users=[old_ticket.technician],
                    subject=f"Ticket Reassigned Away: {instance.title}",
                    content=f"Ticket '{instance.title}' has been reassigned from you.",
                    url=reverse('adminportal:view_ticket', args=[instance.id]), # Corrected URL
                    ticket=instance,
                    notification_type='ticket_reassigned_away'
                )

@receiver(post_save, sender=Client)
def client_post_save(sender, instance, created, **kwargs):
    if created:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        admin_user = User.objects.filter(role='admin').order_by('-id').first()
        if admin_user:
            send_global_notification(
                recipient_users=[admin_user],
                subject=f"New Client Added: {instance.name}",
                content=f"A new client '{instance.name}' (ID: {instance.id}) has been added to the system.",
                url=f"/admin/clients/?highlight=client-{instance.id}", # Link to the clients listing page with highlight
                notification_type='new_client_added_admin'
            )

@receiver(post_save, sender=User)
def user_post_save(sender, instance, created, **kwargs):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    admins = User.objects.filter(role='admin')

    if created and instance.role == 'employee':
        send_global_notification(
            recipient_users=admins,
            subject=f"New Employee Created: {instance.username}",
            content=f"A new employee '{instance.username}' (ID: {instance.id}) has been created.",
            url=f"/admin/employees/?highlight=employee-{instance.id}", # Link to the employees listing page with highlight
            notification_type='new_employee_created_admin'
        )
