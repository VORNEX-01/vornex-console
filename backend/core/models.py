import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

def new_id(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:12]}"

def user_id(): return new_id("usr")
def product_id(): return new_id("prd")
def project_id(): return new_id("prj")
def order_id(): return new_id("ord")
def invoice_id(): return new_id("inv")
def notification_id(): return new_id("ntf")
def activity_id(): return new_id("act")

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("An email address is required")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user
    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("role", "admin")
        extra.setdefault("status", "active")
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_active", True)
        return self.create_user(email, password, **extra)

class User(AbstractBaseUser, PermissionsMixin):
    ROLES = [(x, x.title()) for x in ("admin", "manager", "member", "viewer")]
    STATUSES = [(x, x.title()) for x in ("active", "invited", "suspended")]
    id = models.CharField(primary_key=True, max_length=40, default=user_id, editable=False)
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=80)
    role = models.CharField(max_length=16, choices=ROLES, default="member")
    status = models.CharField(max_length=16, choices=STATUSES, default="active")
    avatar_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]
    def __str__(self): return self.email

class Product(models.Model):
    CATEGORIES = [(x, x.title()) for x in ("electronics","furniture","apparel","stationery","home","sports")]
    STATUSES = [(x, x.title()) for x in ("active","draft","archived")]
    id = models.CharField(primary_key=True, max_length=40, default=product_id, editable=False)
    name = models.CharField(max_length=120)
    sku = models.CharField(max_length=40, unique=True)
    description = models.CharField(max_length=280, blank=True, null=True)
    category = models.CharField(max_length=24, choices=CATEGORIES)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    inventory = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=STATUSES, default="active")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

class Project(models.Model):
    STATUSES = [(x, x.replace("_"," ").title()) for x in ("planning","active","on_hold","completed","archived")]
    id = models.CharField(primary_key=True, max_length=40, default=project_id, editable=False)
    name = models.CharField(max_length=120)
    client = models.CharField(max_length=80)
    owner_name = models.CharField(max_length=80, default="Workspace Admin")
    status = models.CharField(max_length=16, choices=STATUSES, default="planning")
    progress = models.PositiveSmallIntegerField(default=0)
    due_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

class Order(models.Model):
    STATUSES = [(x, x.title()) for x in ("pending","processing","shipped","delivered","cancelled")]
    PAYMENT_STATUSES = [(x, x.title()) for x in ("paid","pending","refunded","failed")]
    id = models.CharField(primary_key=True, max_length=40, default=order_id, editable=False)
    number = models.CharField(max_length=32, unique=True)
    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    items = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=16, choices=STATUSES, default="pending")
    payment_status = models.CharField(max_length=16, choices=PAYMENT_STATUSES, default="pending")
    placed_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

class Invoice(models.Model):
    STATUSES = [(x, x.title()) for x in ("draft","sent","paid","overdue","cancelled")]
    id = models.CharField(primary_key=True, max_length=40, default=invoice_id, editable=False)
    number = models.CharField(max_length=40, unique=True)
    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=16, choices=STATUSES, default="draft")
    issued_at = models.DateTimeField(default=timezone.now)
    due_at = models.DateField(blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

class Notification(models.Model):
    TYPES = [(x, x.title()) for x in ("info","success","warning","error")]
    id = models.CharField(primary_key=True, max_length=40, default=notification_id, editable=False)
    title = models.CharField(max_length=120)
    message = models.CharField(max_length=500)
    type = models.CharField(max_length=12, choices=TYPES, default="info")
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

class ActivityEvent(models.Model):
    id = models.CharField(primary_key=True, max_length=40, default=activity_id, editable=False)
    actor_name = models.CharField(max_length=100)
    action = models.CharField(max_length=24)
    target = models.CharField(max_length=200)
    title = models.CharField(max_length=160, blank=True)
    description = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
