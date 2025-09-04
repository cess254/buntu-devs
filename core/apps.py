from django.apps import AppConfig
from django.contrib.auth import get_user_model

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        import core.signals

        User = get_user_model()
        admin_email = "admin1212@gmail.com"
        admin_password = "1212admin"
        admin_username = "admin" 

        if not User.objects.filter(email=admin_email).exists():
            User.objects.create_superuser(
                username=admin_username,
                email=admin_email,
                password=admin_password
            )
            print(f"Superuser {admin_email} created.")
