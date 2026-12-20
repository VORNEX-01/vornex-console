import json
import os
from datetime import datetime, timedelta, timezone as dt_timezone
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.dateparse import parse_datetime, parse_date

from core.models import (
    ActivityEvent,
    Invoice,
    Notification,
    Order,
    Product,
    Project,
    User,
)


class Command(BaseCommand):
    help = "Load realistic demo data and provision the protected demo accounts."

    fixture_names = (
        "users",
        "products",
        "projects",
        "orders",
        "invoices",
        "notifications",
        "activity",
    )

    def load_fixtures(self):
        core_dir = Path(__file__).resolve().parents[2]
        data_dir = core_dir / "fixtures" / "demo"

        # Keep a local-development fallback, while production uses packaged fixtures.
        if not data_dir.is_dir():
            repository_root = Path(__file__).resolve().parents[4]
            fallback = repository_root / "src" / "data" / "db"
            if fallback.is_dir():
                data_dir = fallback

        missing = [
            name for name in self.fixture_names
            if not (data_dir / f"{name}.json").is_file()
        ]
        if missing:
            raise CommandError(
                "Demo seed fixtures are missing: "
                + ", ".join(missing)
                + f". Expected them in {data_dir}."
            )

        fixtures = {}
        for name in self.fixture_names:
            path = data_dir / f"{name}.json"
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise CommandError(f"Could not read demo fixture {path}: {exc}") from exc
            if not isinstance(data, list) or not data:
                raise CommandError(f"Demo fixture {path} must contain a non-empty JSON array.")
            fixtures[name] = data

        return fixtures

    def handle(self, *args, **options):
        fixtures = self.load_fixtures()

        # Source fixtures were authored around 2026-08-23; keep their timeline
        # recent for the current demo release without changing relative ordering.
        shift = timedelta(days=119)
        fallback_timestamp = datetime(
            2026, 8, 23, 11, 10, 24, 649000, tzinfo=dt_timezone.utc
        ) + shift

        def shifted_datetime(value):
            parsed = parse_datetime(value) if value else None
            return parsed + shift if parsed else None

        def shifted_date(value):
            parsed = parse_date(value) if value else None
            return parsed + shift if parsed else None

        with transaction.atomic():
            for row in fixtures["users"]:
                defaults = {
                    "id": row["id"],
                    "name": row["name"],
                    "role": row.get("role", "member"),
                    "status": row.get("status", "active"),
                    "is_active": row.get("status", "active") == "active",
                    "avatar_url": row.get("avatarUrl"),
                    "created_at": shifted_datetime(row.get("createdAt")) or fallback_timestamp,
                }
                user, created = User.objects.get_or_create(
                    email=row["email"],
                    defaults=defaults,
                )
                if not created:
                    for field, value in defaults.items():
                        if field != "id":
                            setattr(user, field, value)
                    user.save()

            for row in fixtures["products"]:
                Product.objects.update_or_create(
                    id=row["id"],
                    defaults={
                        "name": row["name"],
                        "sku": row["sku"],
                        "description": row.get("description"),
                        "category": row["category"],
                        "price": row["price"],
                        "inventory": row["inventory"],
                        "status": row["status"],
                        "created_at": shifted_datetime(row.get("createdAt")) or fallback_timestamp,
                        "updated_at": shifted_datetime(row.get("updatedAt")),
                    },
                )

            for row in fixtures["projects"]:
                Project.objects.update_or_create(
                    id=row["id"],
                    defaults={
                        "name": row["name"],
                        "client": row["client"],
                        "owner_name": row.get("ownerName", "Workspace Admin"),
                        "status": row["status"],
                        "progress": row["progress"],
                        "due_date": shifted_date(row.get("dueDate")),
                        "created_at": shifted_datetime(row.get("createdAt")) or fallback_timestamp,
                        "updated_at": shifted_datetime(row.get("updatedAt")),
                    },
                )

            for row in fixtures["orders"]:
                Order.objects.update_or_create(
                    id=row["id"],
                    defaults={
                        "number": row["number"],
                        "customer_name": row["customerName"],
                        "customer_email": row["customerEmail"],
                        "items": row["items"],
                        "subtotal": row["subtotal"],
                        "shipping": row["shipping"],
                        "tax": row["tax"],
                        "total": row["total"],
                        "status": row["status"],
                        "payment_status": row["paymentStatus"],
                        "placed_at": shifted_datetime(row.get("placedAt")) or fallback_timestamp,
                        "updated_at": shifted_datetime(row.get("updatedAt")),
                    },
                )

            for row in fixtures["invoices"]:
                Invoice.objects.update_or_create(
                    id=row["id"],
                    defaults={
                        "number": row["number"],
                        "customer_name": row["customerName"],
                        "customer_email": row["customerEmail"],
                        "amount": row["amount"],
                        "status": row["status"],
                        "issued_at": shifted_datetime(row.get("issuedAt")) or fallback_timestamp,
                        "due_at": shifted_date(row.get("dueAt")),
                        "paid_at": shifted_datetime(row.get("paidAt")),
                        "created_at": shifted_datetime(row.get("createdAt")) or fallback_timestamp,
                        "updated_at": shifted_datetime(row.get("updatedAt")),
                    },
                )

            for row in fixtures["notifications"]:
                Notification.objects.update_or_create(
                    id=row["id"],
                    defaults={
                        "title": row["title"],
                        "message": row["message"],
                        "type": row["type"],
                        "read": row["read"],
                        "created_at": shifted_datetime(row.get("createdAt")) or fallback_timestamp,
                    },
                )

            for row in fixtures["activity"]:
                ActivityEvent.objects.update_or_create(
                    id=row["id"],
                    defaults={
                        "actor_name": row["actorName"],
                        "action": row["action"],
                        "target": row["target"],
                        "created_at": shifted_datetime(row.get("createdAt")) or fallback_timestamp,
                    },
                )

            admin_email = os.getenv("DEMO_ADMIN_EMAIL", "demo-admin@vornex.dev")
            admin_password = os.getenv("DEMO_ADMIN_PASSWORD")
            manager_email = os.getenv("DEMO_MANAGER_EMAIL", "demo-manager@vornex.dev")
            manager_password = os.getenv("DEMO_MANAGER_PASSWORD")
            if not admin_password or not manager_password:
                raise CommandError(
                    "Set both DEMO_ADMIN_PASSWORD and DEMO_MANAGER_PASSWORD before seeding."
                )

            admin, _ = User.objects.get_or_create(
                email=admin_email,
                defaults={
                    "name": "Alex Morgan",
                    "role": "admin",
                    "status": "active",
                    "is_staff": False,
                    "is_superuser": False,
                },
            )
            admin.name = "Alex Morgan"
            admin.role = "admin"
            admin.status = "active"
            admin.is_active = True
            admin.is_staff = False
            admin.is_superuser = False
            admin.set_password(admin_password)
            admin.save()

            manager, _ = User.objects.get_or_create(
                email=manager_email,
                defaults={
                    "name": "Morgan Lee",
                    "role": "manager",
                    "status": "active",
                },
            )
            manager.name = "Morgan Lee"
            manager.role = "manager"
            manager.status = "active"
            manager.is_active = True
            manager.is_staff = False
            manager.is_superuser = False
            manager.set_password(manager_password)
            manager.save()

        counts = {
            "users": User.objects.count(),
            "products": Product.objects.count(),
            "projects": Project.objects.count(),
            "orders": Order.objects.count(),
            "invoices": Invoice.objects.count(),
            "notifications": Notification.objects.count(),
            "activity": ActivityEvent.objects.count(),
        }
        summary = ", ".join(f"{name}: {count}" for name, count in counts.items())
        self.stdout.write(self.style.SUCCESS(f"Demo data ready ({summary})."))
