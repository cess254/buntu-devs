from django.core.management.base import BaseCommand, CommandError
from core.models import SystemSetting

class Command(BaseCommand):
    help = 'Toggles the maintenance mode for the system.'

    def add_arguments(self, parser):
        parser.add_argument(
            'action',
            nargs='?', # Makes the argument optional
            type=str,
            help='Specify "on" to enable, "off" to disable, or omit to toggle.',
            choices=['on', 'off', 'toggle'],
            default='toggle'
        )

    def handle(self, *args, **options):
        try:
            system_setting, created = SystemSetting.objects.get_or_create(pk=1)
        except Exception as e:
            raise CommandError(f"Error accessing SystemSetting: {e}. Ensure migrations are applied.")

        action = options['action']
        current_status = system_setting.maintenance_mode

        if action == 'on':
            new_status = True
            message = "Maintenance mode enabled."
        elif action == 'off':
            new_status = False
            message = "Maintenance mode disabled."
        else: # action == 'toggle'
            new_status = not current_status
            message = f"Maintenance mode toggled from {'on' if current_status else 'off'} to {'on' if new_status else 'off'}."

        if new_status == current_status and action != 'toggle':
            self.stdout.write(self.style.WARNING(f"Maintenance mode is already {'on' if current_status else 'off'}. No change made."))
        else:
            system_setting.maintenance_mode = new_status
            system_setting.save()
            self.stdout.write(self.style.SUCCESS(message))

        self.stdout.write(f"Current maintenance mode status: {'ON' if system_setting.maintenance_mode else 'OFF'}")
