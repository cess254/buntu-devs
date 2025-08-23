import secrets
import string
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from core.models import Client, User, SystemSetting # Import SystemSetting
from django.db import transaction

class Command(BaseCommand):
    help = 'Creates missing User accounts for existing Client objects and links them.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to check for clients with missing user accounts...'))

        clients_without_users = Client.objects.filter(user__isnull=True)
        created_count = 0
        skipped_count = 0

        system_settings = SystemSetting.objects.first()
        initial_status = 'active'
        if system_settings and system_settings.user_status_management_enabled:
            # If status management is enabled, new users are active by default.
            pass
        else:
            # If status management is disabled, ensure new users are active.
            initial_status = 'active'

        for client in clients_without_users:
            # Check if a User with this email already exists, but is not linked to this client
            existing_user = User.objects.filter(email=client.email).first()

            if existing_user:
                # If an existing user with the same email is found, link it if it's a client role
                # Check if the existing user is a client and is not already linked to a Client object
                if existing_user.role == 'client' and not Client.objects.filter(user=existing_user).exists():
                    client.user = existing_user
                    client.save()
                    self.stdout.write(self.style.WARNING(f'Linked existing user {existing_user.email} to client {client.name}.'))
                    created_count += 1
                else:
                    self.stdout.write(self.style.WARNING(f'Skipping client {client.name} ({client.email}): A user with this email already exists and is either not a client or already linked.'))
                    skipped_count += 1
                continue # Move to the next client

            try:
                with transaction.atomic():
                    # Generate a random password for the new client user
                    characters = string.ascii_letters + string.digits + string.punctuation
                    default_password = ''.join(secrets.choice(characters) for i in range(12))

                    # Create the User object for the client
                    user = User.objects.create(
                        email=client.email,
                        username=client.name,
                        role='client',
                        password=make_password(default_password),
                        status=initial_status,
                    )
                    user.save()

                    # Link the newly created User to the Client
                    client.user = user
                    client.save()
                    created_count += 1
                    self.stdout.write(self.style.SUCCESS(f'Successfully created user for client: {client.name} ({client.email})'))

            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error creating user for client {client.name} ({client.email}): {e}'))
                skipped_count += 1

        self.stdout.write(self.style.SUCCESS(f'Finished processing. Created {created_count} new user accounts. Skipped {skipped_count} clients.'))
