from django.core.management.base import BaseCommand
from django.core.management.base import CommandError

class Command(BaseCommand):
    help = "Deprecated: API key auth is disabled for /api/v1."

    def add_arguments(self, parser):
        parser.add_argument("--org-slug", required=True, help="Organization slug")
        parser.add_argument("--name", required=True, help="API key name")
        parser.add_argument(
            "--scopes",
            default="ticket.read,ticket.write,rbac.read",
            help="Comma-separated scopes",
        )
        parser.add_argument("--created-by-email", default="", help="Optional creator user email")
        parser.add_argument("--rate-limit", type=int, default=120, help="Requests per minute")

    def handle(self, *args, **options):
        raise CommandError(
            "API key issuance is disabled. Use JWT access tokens and rotating refresh tokens via /api/v1/auth endpoints."
        )
