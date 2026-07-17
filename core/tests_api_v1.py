from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from core.models import AutomationExecution
from core.models import Client
from core.models import Organization
from core.models import PlatformPermission
from core.models import Role
from core.models import RolePermission
from core.models import Team
from core.models import Ticket
from core.models import User
from core.models import UserRole


class ApiV1Tests(APITestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="Org One", slug="org-one")
        self.team = Team.objects.create(organization=self.org, name="Core Team")
        self.user = User.objects.create_user(
            email="admin@orgone.com",
            username="admin-one",
            password="StrongPass123!",
            role="admin",
            organization=self.org,
            team=self.team,
            status="active",
        )
        self.client_profile = Client.objects.create(
            organization=self.org,
            name="Client One",
            email="client1@orgone.com",
            phone="123456789",
            status="active",
        )
        self.ticket = Ticket.objects.create(
            organization=self.org,
            team=self.team,
            title="Ticket One",
            description="Issue details",
            creator=self.user,
            client=self.client_profile,
            priority="medium",
            status="pending",
        )
        self.employee = User.objects.create_user(
            email="employee@orgone.com",
            username="employee-one",
            password="StrongPass123!",
            role="employee",
            organization=self.org,
            team=self.team,
            status="active",
        )
        self.observer = User.objects.create_user(
            email="observer@orgone.com",
            username="observer-one",
            password="StrongPass123!",
            role="observer",
            organization=self.org,
            team=self.team,
            status="active",
        )

        self.other_org = Organization.objects.create(name="Org Two", slug="org-two")
        self.other_team = Team.objects.create(organization=self.other_org, name="Ops Team")
        self.other_user = User.objects.create_user(
            email="admin@orgtwo.com",
            username="admin-two",
            password="StrongPass123!",
            role="admin",
            organization=self.other_org,
            team=self.other_team,
            status="active",
        )
        self.other_client = Client.objects.create(
            organization=self.other_org,
            name="Client Two",
            email="client2@orgtwo.com",
            phone="222222",
            status="active",
        )
        self.other_ticket = Ticket.objects.create(
            organization=self.other_org,
            team=self.other_team,
            title="Other Tenant Ticket",
            description="Hidden ticket",
            creator=self.other_user,
            client=self.other_client,
            priority="low",
            status="pending",
        )

    def auth_login(self):
        return self.auth_login_for(self.user.email)

    def auth_login_for(self, email, password="StrongPass123!"):
        response = self.client.post(
            reverse("api_auth_login"),
            {"email": email, "password": password},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response.data["data"]["access_token"]

    def test_jwt_login_and_ticket_list_scoped(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(reverse("api_tickets"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = {item["id"] for item in response.data["data"]["results"]}
        self.assertIn(self.ticket.id, ids)
        self.assertNotIn(self.other_ticket.id, ids)

    def test_patch_ticket_blocks_cross_tenant_access(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.patch(
            reverse("api_ticket_update", kwargs={"ticket_id": self.other_ticket.id}),
            {"status": "completed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_ticket_list_requires_bearer_token(self):
        response = self.client.get(reverse("api_tickets"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data["error"]["code"], "auth_missing")

    def test_bulk_patch_updates_only_current_tenant_tickets(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.patch(
            reverse("api_tickets"),
            {
                "ticket_ids": [self.ticket.id, self.other_ticket.id],
                "updates": {"status": "completed"},
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.ticket.refresh_from_db()
        self.other_ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, "completed")
        self.assertEqual(self.other_ticket.status, "pending")

    def test_ticket_comments_list_and_create_are_scoped(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        create_response = self.client.post(
            reverse("api_ticket_comment", kwargs={"ticket_id": self.ticket.id}),
            {"content": "Initial comment", "visibility": "public"},
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        list_response = self.client.get(
            reverse("api_ticket_comment", kwargs={"ticket_id": self.ticket.id}),
        )
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        results = list_response.data["data"]["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["content"], "Initial comment")

    def test_refresh_rotation_returns_new_access_token(self):
        login_response = self.client.post(
            reverse("api_auth_login"),
            {"email": self.user.email, "password": "StrongPass123!"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        refresh_token = login_response.data["data"]["refresh_token"]

        refresh_response = self.client.post(
            reverse("api_auth_refresh"),
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn("access_token", refresh_response.data["data"])
        self.assertIn("refresh_token", refresh_response.data["data"])

    def test_tenant_header_blocks_cross_org_override(self):
        token = self.auth_login()
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}",
            HTTP_X_ORGANIZATION_ID=str(self.other_org.id),
        )
        response = self.client.get(reverse("api_tickets"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn(response.data["error"]["code"], {"tenant_missing", "tenant_claim_mismatch"})

    def test_webhooks_list_endpoint_available(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(reverse("api_webhooks"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data["data"])

    def test_ticket_comment_requires_ticket_comment_permission(self):
        token = self.auth_login_for(self.observer.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.post(
            reverse("api_ticket_comment", kwargs={"ticket_id": self.ticket.id}),
            {"content": "Observer comment", "visibility": "public"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["error"]["code"], "permission_denied")

    def test_webhooks_require_webhook_manage_permission(self):
        token = self.auth_login_for(self.employee.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.get(reverse("api_webhooks"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["error"]["code"], "permission_denied")

    def test_ticket_transition_requires_ticket_transition_permission(self):
        limited_user = User.objects.create_user(
            email="limited@orgone.com",
            username="limited-updater",
            password="StrongPass123!",
            role="observer",
            organization=self.org,
            team=self.team,
            status="active",
        )

        update_permission, _ = PlatformPermission.objects.get_or_create(
            code="ticket.update",
            defaults={"name": "Update ticket", "category": "ticket"},
        )
        role = Role.objects.create(organization=self.org, name="LIMITED_UPDATER")
        RolePermission.objects.create(role=role, permission=update_permission)
        UserRole.objects.create(user=limited_user, role=role, assigned_by=self.user)

        token = self.auth_login_for(limited_user.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        title_update = self.client.patch(
            reverse("api_ticket_update", kwargs={"ticket_id": self.ticket.id}),
            {"title": "Updated title via ticket.update"},
            format="json",
        )
        self.assertEqual(title_update.status_code, status.HTTP_200_OK)

        status_update = self.client.patch(
            reverse("api_ticket_update", kwargs={"ticket_id": self.ticket.id}),
            {"status": "completed"},
            format="json",
        )
        self.assertEqual(status_update.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(status_update.data["error"]["code"], "permission_denied")

        transition_response = self.client.post(
            reverse("api_ticket_transition", kwargs={"ticket_id": self.ticket.id}),
            {"to_status": "completed", "reason": "No transition permission"},
            format="json",
        )
        self.assertEqual(transition_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(transition_response.data["error"]["code"], "permission_denied")

    def test_users_me_profile_update(self):
        token = self.auth_login_for(self.employee.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.patch(
            reverse("api_users_me"),
            {
                "first_name": "Grace",
                "last_name": "Hopper",
                "phone_number": "5551234",
                "two_factor_enabled": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.first_name, "Grace")
        self.assertEqual(self.employee.last_name, "Hopper")
        self.assertEqual(self.employee.phone_number, "5551234")
        self.assertTrue(self.employee.two_factor_enabled)

    def test_users_change_password(self):
        token = self.auth_login_for(self.employee.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.post(
            reverse("api_users_change_password"),
            {
                "current_password": "StrongPass123!",
                "new_password": "StrongPass123!#",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["data"]["password_changed"])

        self.client.credentials()
        old_password_login = self.client.post(
            reverse("api_auth_login"),
            {"email": self.employee.email, "password": "StrongPass123!"},
            format="json",
        )
        self.assertEqual(old_password_login.status_code, status.HTTP_401_UNAUTHORIZED)

        new_password_login = self.client.post(
            reverse("api_auth_login"),
            {"email": self.employee.email, "password": "StrongPass123!#"},
            format="json",
        )
        self.assertEqual(new_password_login.status_code, status.HTTP_200_OK)

    def test_notification_preferences_update(self):
        token = self.auth_login_for(self.employee.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.patch(
            reverse("api_notification_preferences"),
            {
                "email_notifications_enabled": True,
                "email_new_ticket_assigned": True,
                "notify_on_assignment": True,
                "default_comment_visibility": "private",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employee.refresh_from_db()
        self.assertTrue(self.employee.email_notifications_enabled)
        self.assertTrue(self.employee.email_new_ticket_assigned)
        self.assertTrue(self.employee.notify_on_assignment)
        self.assertEqual(self.employee.default_comment_visibility, "private")

    def test_messages_send_and_receive(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        send_response = self.client.post(
            reverse("api_messages"),
            {
                "recipient_id": self.employee.id,
                "content": "Please check ticket #1.",
            },
            format="json",
        )
        self.assertEqual(send_response.status_code, status.HTTP_201_CREATED)
        message_id = send_response.data["data"]["id"]

        employee_token = self.auth_login_for(self.employee.email)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {employee_token}")

        inbox_response = self.client.get(reverse("api_messages"), {"filter": "all"})
        self.assertEqual(inbox_response.status_code, status.HTTP_200_OK)
        inbox_ids = {row["id"] for row in inbox_response.data["data"]["results"]}
        self.assertIn(message_id, inbox_ids)

        mark_read_response = self.client.post(reverse("api_messages_mark_all_read"), {}, format="json")
        self.assertEqual(mark_read_response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(mark_read_response.data["data"]["updated_count"], 1)

    def test_messages_cross_tenant_send_blocked(self):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        response = self.client.post(
            reverse("api_messages"),
            {
                "recipient_id": self.other_user.id,
                "content": "Cross-tenant message should fail.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], "not_found")

    def test_legacy_template_mutation_routes_are_disabled(self):
        core_route = self.client.post(reverse("core:toggle_like", kwargs={"comment_id": self.ticket.id}))
        self.assertEqual(core_route.status_code, status.HTTP_410_GONE)
        self.assertEqual(core_route.json()["error"]["code"], "legacy_mutation_disabled")

        self.client.force_login(self.user)
        admin_route = self.client.post(reverse("adminportal:profile_settings"), {"clear_profile_picture": "1"})
        self.assertEqual(admin_route.status_code, status.HTTP_410_GONE)
        self.assertEqual(admin_route.json()["error"]["code"], "legacy_mutation_disabled")

        self.client.force_login(self.employee)
        employee_route = self.client.post(
            reverse("employeeportal:ticket_detail_page", kwargs={"pk": self.ticket.id}),
            {"content": "legacy comment"},
        )
        self.assertEqual(employee_route.status_code, status.HTTP_410_GONE)
        self.assertEqual(employee_route.json()["error"]["code"], "legacy_mutation_disabled")

    @patch("helpdesk.apps.automation.services.rule_engine.execute_automation_rule.delay")
    def test_ticket_create_triggers_automation_execution(self, delay_mock):
        token = self.auth_login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        create_rule_response = self.client.post(
            reverse("api_automations"),
            {
                "name": "Auto complete high priority",
                "trigger": "ticket.created",
                "conditions": {"ticket": {"priority": "high"}},
                "actions": {"set_status": "pending_approval"},
            },
            format="json",
        )
        self.assertEqual(create_rule_response.status_code, status.HTTP_201_CREATED)

        create_ticket_response = self.client.post(
            reverse("api_tickets"),
            {
                "title": "Automation Candidate",
                "description": "test",
                "priority": "high",
                "client_id": self.client_profile.id,
            },
            format="json",
        )
        self.assertEqual(create_ticket_response.status_code, status.HTTP_201_CREATED)

        created_ticket_id = create_ticket_response.data["data"]["id"]
        execution = AutomationExecution.objects.filter(ticket_id=created_ticket_id).first()
        self.assertIsNotNone(execution)
        self.assertEqual(execution.trigger_event, "ticket.created")
        delay_mock.assert_called_once_with(execution.id)
