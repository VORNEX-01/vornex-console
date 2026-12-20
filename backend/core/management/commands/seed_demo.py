import json
import os
from datetime import timedelta
from pathlib import Path
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime, parse_date
from core.models import User, Product, Project, Order, Invoice, Notification, ActivityEvent

class Command(BaseCommand):
    help = "Load realistic local demo data and create a development administrator."

    def handle(self, *args, **options):
        root = Path(__file__).resolve().parents[4]
        data_dir = root / "src" / "data" / "db"
        def rows(name):
            path = data_dir / f"{name}.json"
            return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

        # Source fixtures were authored around 2026-08-23; shift the complete
        # sample timeline into the current demo window without changing order.
        shift = timedelta(days=119)
        def dt(value):
            parsed = parse_datetime(value) if value else None
            return parsed + shift if parsed else None
        def shifted_date(value):
            parsed = parse_date(value) if value else None
            return parsed + shift if parsed else None

        for row in rows("users"):
            user, _ = User.objects.get_or_create(email=row["email"], defaults={
                "id":row["id"],"name":row["name"],"role":row.get("role","member"),
                "status":row.get("status","active"),"is_active":row.get("status","active")=="active"
            })
            if user.name != row["name"] or user.role != row.get("role","member"):
                user.name = row["name"]
                user.role = row.get("role","member")
                user.status = row.get("status","active")
                user.is_active = user.status == "active"
                user.save()

        for row in rows("products"):
            Product.objects.update_or_create(id=row["id"],defaults={
                "name":row["name"],"sku":row["sku"],"description":row.get("description"),
                "category":row["category"],"price":row["price"],"inventory":row["inventory"],
                "status":row["status"],"created_at":dt(row.get("createdAt")),"updated_at":dt(row.get("updatedAt"))
            })
        for row in rows("projects"):
            Project.objects.update_or_create(id=row["id"],defaults={
                "name":row["name"],"client":row["client"],"owner_name":row.get("ownerName","Workspace Admin"),
                "status":row["status"],"progress":row["progress"],"due_date":shifted_date(row.get("dueDate")),
                "created_at":dt(row.get("createdAt")),"updated_at":dt(row.get("updatedAt"))
            })
        for row in rows("orders"):
            Order.objects.update_or_create(id=row["id"],defaults={
                "number":row["number"],"customer_name":row["customerName"],"customer_email":row["customerEmail"],
                "items":row["items"],"subtotal":row["subtotal"],"shipping":row["shipping"],"tax":row["tax"],
                "total":row["total"],"status":row["status"],"payment_status":row["paymentStatus"],
                "placed_at":dt(row.get("placedAt")),"updated_at":dt(row.get("updatedAt"))
            })
        for row in rows("invoices"):
            Invoice.objects.update_or_create(id=row["id"],defaults={
                "number":row["number"],"customer_name":row["customerName"],"customer_email":row["customerEmail"],
                "amount":row["amount"],"status":row["status"],"issued_at":dt(row.get("issuedAt")),
                "due_at":shifted_date(row.get("dueAt")),"paid_at":dt(row.get("paidAt")),
                "created_at":dt(row.get("createdAt")),"updated_at":dt(row.get("updatedAt"))
            })
        for row in rows("notifications"):
            Notification.objects.update_or_create(id=row["id"],defaults={
                "title":row["title"],"message":row["message"],"type":row["type"],
                "read":row["read"],"created_at":dt(row.get("createdAt"))
            })
        for row in rows("activity"):
            ActivityEvent.objects.update_or_create(id=row["id"],defaults={
                "actor_name":row["actorName"],"action":row["action"],"target":row["target"],
                "created_at":dt(row.get("createdAt"))
            })

        email = os.getenv("DEMO_ADMIN_EMAIL","demo-admin@vornex.dev")
        password = os.getenv("DEMO_ADMIN_PASSWORD")
        if not password:
            from django.core.management.base import CommandError
            raise CommandError("Set DEMO_ADMIN_PASSWORD before seeding the local administrator.")
        admin, _ = User.objects.get_or_create(email=email,defaults={
            "name":"Alex Morgan","role":"admin","status":"active","is_staff":False,"is_superuser":False
        })
        admin.name = "Alex Morgan"
        admin.role = "admin"
        admin.status = "active"
        admin.is_active = True
        admin.is_staff = False
        admin.is_superuser = False
        admin.set_password(password)
        admin.save()
        manager_email = os.getenv("DEMO_MANAGER_EMAIL", "demo-manager@vornex.dev")
        manager_password = os.getenv("DEMO_MANAGER_PASSWORD")
        if not manager_password:
            raise CommandError("Set DEMO_MANAGER_PASSWORD before seeding the demo manager.")
        manager, _ = User.objects.get_or_create(email=manager_email, defaults={
            "name": "Morgan Lee", "role": "manager", "status": "active",
        })
        manager.name = "Morgan Lee"
        manager.role = "manager"
        manager.status = "active"
        manager.is_active = True
        manager.is_staff = False
        manager.is_superuser = False
        manager.set_password(manager_password)
        manager.save()
        self.stdout.write(self.style.SUCCESS(f"Demo data ready. Admin: {email}; Manager: {manager_email}"))
