from django.core.management.base import BaseCommand
from django.urls import reverse, NoReverseMatch
from core.models import Notification, Ticket
import re

class Command(BaseCommand):
    help = 'Updates URLs for existing notifications to point to the correct ticket view page.'

    def handle(self, *args, **options):
        self.stdout.write("Starting to update notification URLs...")
        
        updated_count = 0
        skipped_count = 0
        error_count = 0

        notifications = Notification.objects.all()
        for notification in notifications:
            try:
                # Attempt to extract ticket ID from content or existing URL
                # Attempt to extract IDs and determine the correct URL
                new_url = None
                
                # Try to match ticket URLs
                ticket_id_match = re.search(r'Ticket #(\d+)', notification.content)
                if not ticket_id_match and notification.url:
                    ticket_id_match = re.search(r'/tickets/(\d+)/', notification.url)

                if ticket_id_match:
                    ticket_id = int(ticket_id_match.group(1))
                    try:
                        # Verify if the ticket actually exists
                        Ticket.objects.get(id=ticket_id) # Just check existence
                        new_url = reverse('adminportal:view_ticket', args=[ticket_id])
                    except Ticket.DoesNotExist:
                        self.stdout.write(self.style.WARNING(f"Skipped notification {notification.id}: Associated Ticket #{ticket_id} not found."))
                        skipped_count += 1
                        continue
                    except NoReverseMatch:
                        self.stdout.write(self.style.ERROR(f"Error updating notification {notification.id}: 'adminportal:view_ticket' URL pattern not found. Check your urls.py."))
                        error_count += 1
                        continue
                
                # Try to match client URLs
                if not new_url: # Only try if a ticket URL wasn't found
                    client_id_content_match = re.search(r'client \'[^\']+\' \(ID: (\d+)\) has been added', notification.content)
                    client_id_url_match = None
                    if notification.url:
                        client_id_url_match = re.search(r'/clients/(\d+)/', notification.url) # For old malformed URLs

                    if client_id_content_match or client_id_url_match:
                        client_id = int(client_id_content_match.group(1)) if client_id_content_match else int(client_id_url_match.group(1))
                        new_url = reverse('adminportal:clients') + f'?highlight=client-{client_id}'
                
                # Try to match employee URLs
                if not new_url: # Only try if a ticket or client URL wasn't found
                    employee_id_content_match = re.search(r'employee \'[^\']+\' \(ID: (\d+)\) has been created', notification.content)
                    employee_id_url_match = None
                    if notification.url:
                        employee_id_url_match = re.search(r'/employees/(\d+)/', notification.url) # For old malformed URLs
                    
                    if employee_id_content_match or employee_id_url_match:
                        employee_id = int(employee_id_content_match.group(1)) if employee_id_content_match else int(employee_id_url_match.group(1))
                        new_url = reverse('adminportal:employees') + f'?highlight=employee-{employee_id}'

                if new_url:
                    if notification.url != new_url:
                        notification.url = new_url
                        notification.save()
                        updated_count += 1
                        self.stdout.write(self.style.SUCCESS(f"Updated notification {notification.id} to URL: {new_url}"))
                    else:
                        skipped_count += 1
                        self.stdout.write(f"Skipped notification {notification.id}: URL already correct.")
                else:
                    self.stdout.write(self.style.WARNING(f"Skipped notification {notification.id}: Could not determine a new URL based on content or existing URL."))
                    skipped_count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"An unexpected error occurred for notification {notification.id}: {e}"))
                error_count += 1

        self.stdout.write(self.style.SUCCESS(f"\nNotification URL update complete."))
        self.stdout.write(self.style.SUCCESS(f"Total updated: {updated_count}"))
        self.stdout.write(self.style.WARNING(f"Total skipped: {skipped_count}"))
        self.stdout.write(self.style.ERROR(f"Total errors: {error_count}"))
