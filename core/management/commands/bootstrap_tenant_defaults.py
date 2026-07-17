from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from core.models import Client
from core.models import Organization
from core.models import OrganizationMembership
from core.models import Team
from core.models import Ticket
from core.models import User


class Command(BaseCommand):
    help = "Backfill missing tenant ownership to a default organization and team."

    def add_arguments(self, parser):
        parser.add_argument("--org-name", default="Default Organization")
        parser.add_argument("--team-name", default="Default Team")
        parser.add_argument("--dry-run", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        org_name = options["org_name"].strip()
        team_name = options["team_name"].strip()
        dry_run = options["dry_run"]

        slug = slugify(org_name) or "default-organization"
        organization, _ = Organization.objects.get_or_create(
            slug=slug,
            defaults={"name": org_name, "plan": "starter", "is_active": True},
        )
        team, _ = Team.objects.get_or_create(
            organization=organization,
            name=team_name,
            defaults={"is_default": True},
        )

        users_updated = User.objects.filter(organization__isnull=True).update(organization=organization)
        clients_updated = Client.objects.filter(organization__isnull=True).update(organization=organization)
        tickets_updated = Ticket.objects.filter(organization__isnull=True).update(organization=organization)

        # Assign team if user has none.
        users_team_updated = User.objects.filter(organization=organization, team__isnull=True).update(team=team)
        tickets_team_updated = Ticket.objects.filter(organization=organization, team__isnull=True).update(team=team)
        memberships_created = 0
        for user in User.objects.filter(organization__isnull=False).only("id", "organization_id", "role"):
            _, created = OrganizationMembership.objects.get_or_create(
                organization_id=user.organization_id,
                user_id=user.id,
                defaults={
                    "role": "owner" if user.role == "admin" else "member",
                    "is_active": user.status == "active",
                },
            )
            if created:
                memberships_created += 1

        if dry_run:
            transaction.set_rollback(True)
            self.stdout.write(self.style.WARNING("Dry-run mode: transaction rolled back."))

        self.stdout.write(self.style.SUCCESS("Tenant bootstrap completed."))
        self.stdout.write(f"Organization: {organization.id} ({organization.name})")
        self.stdout.write(f"Team: {team.id} ({team.name})")
        self.stdout.write(f"Users updated: {users_updated}")
        self.stdout.write(f"Clients updated: {clients_updated}")
        self.stdout.write(f"Tickets updated: {tickets_updated}")
        self.stdout.write(f"Users team backfilled: {users_team_updated}")
        self.stdout.write(f"Tickets team backfilled: {tickets_team_updated}")
        self.stdout.write(f"Memberships created: {memberships_created}")
