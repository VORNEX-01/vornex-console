import os
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from core.models import (
    ActivityEvent,
    Invoice,
    Notification,
    Order,
    Product,
    Project,
    User,
)


class DemoSeedCommandTests(TestCase):
    def test_seed_loads_complete_fixture_set_and_is_idempotent(self):
        demo_env = {
            "DEMO_ADMIN_EMAIL": "demo-admin@vornex.dev",
            "DEMO_ADMIN_PASSWORD": "SeedAdminPass!2026",
            "DEMO_MANAGER_EMAIL": "demo-manager@vornex.dev",
            "DEMO_MANAGER_PASSWORD": "SeedManagerPass!2026",
        }
        output = StringIO()

        with patch.dict(os.environ, demo_env):
            call_command("seed_demo", stdout=output)

            seeded_counts = {
                "users": User.objects.count(),
                "products": Product.objects.count(),
                "projects": Project.objects.count(),
                "orders": Order.objects.count(),
                "invoices": Invoice.objects.count(),
                "notifications": Notification.objects.count(),
                "activity": ActivityEvent.objects.count(),
            }

            self.assertGreaterEqual(seeded_counts["users"], 44)
            self.assertEqual(seeded_counts["products"], 33)
            self.assertEqual(seeded_counts["projects"], 30)
            self.assertEqual(seeded_counts["orders"], 72)
            self.assertEqual(seeded_counts["invoices"], 42)
            self.assertEqual(seeded_counts["notifications"], 7)
            self.assertEqual(seeded_counts["activity"], 26)

            client = APIClient()
            admin_login = client.post(
                "/api/auth/login",
                {
                    "email": demo_env["DEMO_ADMIN_EMAIL"],
                    "password": demo_env["DEMO_ADMIN_PASSWORD"],
                },
                format="json",
            )
            self.assertEqual(admin_login.status_code, 200)
            self.assertTrue(admin_login.data["token"])
            client.credentials(
                HTTP_AUTHORIZATION=f"Bearer {admin_login.data['token']}"
            )

            products = client.get("/api/products?page=1&pageSize=100")
            projects = client.get("/api/projects?page=1&pageSize=100")
            orders = client.get("/api/orders?page=1&pageSize=100")
            invoices = client.get("/api/invoices?page=1&pageSize=100")
            dashboard = client.get("/api/dashboard/overview")
            activity = client.get("/api/dashboard/activity?limit=10")

            self.assertEqual(products.status_code, 200)
            self.assertEqual(products.data["meta"]["total"], 33)
            self.assertEqual(projects.status_code, 200)
            self.assertEqual(projects.data["meta"]["total"], 30)
            self.assertEqual(orders.status_code, 200)
            self.assertEqual(orders.data["meta"]["total"], 72)
            self.assertEqual(invoices.status_code, 200)
            self.assertEqual(invoices.data["meta"]["total"], 42)
            self.assertEqual(dashboard.status_code, 200)
            kpis = {item["id"]: item["value"] for item in dashboard.data["data"]["kpis"]}
            self.assertGreater(kpis["revenue"], 0)
            self.assertEqual(kpis["orders"], 72)
            self.assertGreater(kpis["customers"], 0)
            self.assertEqual(activity.status_code, 200)
            self.assertGreater(len(activity.data["data"]), 0)

            manager_login = APIClient().post(
                "/api/auth/login",
                {
                    "email": demo_env["DEMO_MANAGER_EMAIL"],
                    "password": demo_env["DEMO_MANAGER_PASSWORD"],
                },
                format="json",
            )
            self.assertEqual(manager_login.status_code, 200)
            self.assertEqual(manager_login.data["user"]["role"], "manager")

            before_repeat_seed = {
                "users": User.objects.count(),
                "products": Product.objects.count(),
                "projects": Project.objects.count(),
                "orders": Order.objects.count(),
                "invoices": Invoice.objects.count(),
                "notifications": Notification.objects.count(),
                "activity": ActivityEvent.objects.count(),
            }
            call_command("seed_demo", stdout=StringIO())

        after_repeat_seed = {
            "users": User.objects.count(),
            "products": Product.objects.count(),
            "projects": Project.objects.count(),
            "orders": Order.objects.count(),
            "invoices": Invoice.objects.count(),
            "notifications": Notification.objects.count(),
            "activity": ActivityEvent.objects.count(),
        }
        self.assertEqual(after_repeat_seed, before_repeat_seed)
        self.assertIn("Demo data ready", output.getvalue())
