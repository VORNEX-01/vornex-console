from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APIClient
from .models import User, Product, Project, Order, Invoice, Notification

class ConsoleApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            email="admin@test.local", password="StrongPass!2026", name="Test Admin"
        )
        cls.product = Product.objects.create(
            name="Studio Headphones", sku="TEST-001", category="electronics",
            price=Decimal("149.00"), inventory=12, status="active"
        )
        cls.order = Order.objects.create(
            number="ORD-TEST-1", customer_name="Taylor Reed",
            customer_email="taylor@example.com", items=[{"productId":cls.product.id,"name":cls.product.name,"quantity":1,"unitPrice":149}],
            subtotal=149, shipping=0, tax=0, total=149, status="pending", payment_status="paid"
        )
        cls.invoice = Invoice.objects.create(
            number="INV-TEST-1", customer_name="Taylor Reed",
            customer_email="taylor@example.com", amount=149, status="sent"
        )
        cls.notification = Notification.objects.create(
            title="New order", message="A new order was placed.", type="success"
        )

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_health_is_public(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ok")

    def test_login_returns_jwt_and_user(self):
        self.client.force_authenticate(user=None)
        response = self.client.post("/api/auth/login", {
            "email":"admin@test.local","password":"StrongPass!2026"
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["token"])
        self.assertEqual(response.data["user"]["email"], "admin@test.local")

    def test_protected_products_require_authentication(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get("/api/products").status_code, 401)

    def test_product_list_uses_api_pagination_contract(self):
        response = self.client.get("/api/products?page=1&pageSize=5")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["meta"]["total"], 1)
        self.assertEqual(response.data["data"][0]["sku"], "TEST-001")

    def test_product_create_and_update(self):
        created = self.client.post("/api/products", {
            "name":"Desk Lamp","category":"home","price":"39.90","inventory":8,"status":"active"
        }, format="json")
        self.assertEqual(created.status_code, 201)
        product_id = created.data["id"]
        updated = self.client.patch(f"/api/products/{product_id}", {"inventory":5}, format="json")
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["inventory"], 5)

    def test_project_create(self):
        response = self.client.post("/api/projects", {
            "name":"Website Refresh","client":"Northwind","status":"active","progress":25
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["ownerName"], "Test Admin")

    def test_order_status_update(self):
        response = self.client.patch(f"/api/orders/{self.order.id}", {"status":"processing"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "processing")

    def test_invoice_status_update(self):
        response = self.client.patch(f"/api/invoices/{self.invoice.id}", {"status":"paid"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "paid")
        self.invoice.refresh_from_db()
        self.assertIsNotNone(self.invoice.paid_at)

    def test_notification_read_actions(self):
        response = self.client.post(f"/api/notifications/{self.notification.id}/read")
        self.assertEqual(response.status_code, 204)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.read)

    def test_user_mutations_are_admin_only(self):
        manager = User.objects.create_user(email="manager@test.local", password="StrongPass!2026", name="Manager", role="manager")
        client = APIClient()
        client.force_authenticate(manager)
        response = client.post("/api/users", {"name":"New Member","email":"new@test.local","role":"member"}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_signup_creates_read_only_viewer_and_jwt(self):
        self.client.force_authenticate(user=None)
        response = self.client.post("/api/auth/signup", {
            "name": "Demo Visitor", "email": "visitor@test.local", "password": "ViewerPass!2026"
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user"]["role"], "viewer")
        self.assertTrue(response.data["token"])

    def test_demo_accounts_cannot_mutate_records(self):
        demo = User.objects.create_user(email="demo-manager@test.local", password="StrongPass!2026", name="Demo Manager", role="manager")
        client = APIClient()
        client.force_authenticate(demo)
        response = client.patch(f"/api/orders/{self.order.id}", {"status": "shipped"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "pending")

    def test_demo_admin_cannot_mutate_users(self):
        demo_admin = User.objects.create_user(email="demo-admin@test.local", password="StrongPass!2026", name="Demo Admin", role="admin")
        client = APIClient()
        client.force_authenticate(demo_admin)
        response = client.post("/api/users", {"name":"Blocked User","email":"blocked@test.local","role":"member"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.filter(email="blocked@test.local").exists())

    def test_signup_rejects_invalid_email_and_short_password(self):
        self.client.force_authenticate(user=None)
        for payload in (
            {"name":"Visitor","email":"bad-email","password":"ViewerPass!2026"},
            {"name":"Visitor","email":"valid@test.local","password":"short"},
        ):
            response = self.client.post("/api/auth/signup", payload, format="json")
            self.assertEqual(response.status_code, 400)

    def test_signup_rejects_duplicate_email_case_insensitively(self):
        self.client.force_authenticate(user=None)
        response = self.client.post("/api/auth/signup", {
            "name":"Duplicate", "email":"ADMIN@test.local", "password":"ViewerPass!2026"
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_demo_user_can_read_but_cannot_patch_profile(self):
        demo = User.objects.create_user(email="demo-manager@test.local", password="StrongPass!2026", name="Demo Manager", role="manager")
        client = APIClient()
        client.force_authenticate(demo)
        self.assertEqual(client.get("/api/auth/me").status_code, 200)
        response = client.patch("/api/auth/me", {"name":"Changed"}, format="json")
        self.assertEqual(response.status_code, 403)
        demo.refresh_from_db()
        self.assertEqual(demo.name, "Demo Manager")

    def test_dashboard_and_analytics_shapes(self):
        dashboard = self.client.get("/api/dashboard/overview")
        analytics = self.client.get("/api/analytics/overview?range=7d")
        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(len(dashboard.data["data"]["kpis"]), 3)
        self.assertEqual(analytics.status_code, 200)
        self.assertEqual(analytics.data["data"]["range"], "7d")
        self.assertEqual(len(analytics.data["data"]["series"]), 7)
