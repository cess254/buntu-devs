from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        import core.signals


from django.contrib.auth import get_user_model
from django.conf import settings

class YourAppConfig(AppConfig):
    name = 'your_app'

    def ready(self):
        User = get_user_model()
        if not User.objects.filter(email="admin1212@gmail.com").exists():
            User.objects.create_superuser(email="admin1212@gmail.com", password="1212admin")
