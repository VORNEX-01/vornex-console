from rest_framework import serializers
from .models import User, Product, Project, Order, Invoice, Notification, ActivityEvent

class UserSerializer(serializers.ModelSerializer):
    avatarUrl = serializers.CharField(source="avatar_url", allow_null=True, required=False)
    lastLoginAt = serializers.DateTimeField(source="last_login", allow_null=True, read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    class Meta:
        model = User
        fields = ("id","name","email","role","status","avatarUrl","lastLoginAt","createdAt","updatedAt")
        read_only_fields = ("id","lastLoginAt","createdAt","updatedAt")

class ProductSerializer(serializers.ModelSerializer):
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    class Meta:
        model = Product
        fields = ("id","name","sku","description","category","price","inventory","status","createdAt","updatedAt")
        read_only_fields = ("id","sku","createdAt","updatedAt")

class ProjectSerializer(serializers.ModelSerializer):
    ownerName = serializers.CharField(source="owner_name", required=False)
    dueDate = serializers.DateField(source="due_date", allow_null=True, required=False)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    class Meta:
        model = Project
        fields = ("id","name","client","ownerName","status","progress","dueDate","createdAt","updatedAt")
        read_only_fields = ("id","createdAt","updatedAt")

class OrderSerializer(serializers.ModelSerializer):
    customerName = serializers.CharField(source="customer_name", read_only=True)
    customerEmail = serializers.EmailField(source="customer_email", read_only=True)
    paymentStatus = serializers.CharField(source="payment_status", required=False)
    placedAt = serializers.DateTimeField(source="placed_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    class Meta:
        model = Order
        fields = ("id","number","customerName","customerEmail","items","subtotal","shipping","tax","total","status","paymentStatus","placedAt","updatedAt")
        read_only_fields = ("id","number","customerName","customerEmail","items","subtotal","shipping","tax","total","placedAt","updatedAt")

class InvoiceSerializer(serializers.ModelSerializer):
    customerName = serializers.CharField(source="customer_name", read_only=True)
    customerEmail = serializers.EmailField(source="customer_email", read_only=True)
    issuedAt = serializers.DateTimeField(source="issued_at", read_only=True)
    dueAt = serializers.DateField(source="due_at", allow_null=True, read_only=True)
    paidAt = serializers.DateTimeField(source="paid_at", allow_null=True, read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    class Meta:
        model = Invoice
        fields = ("id","number","customerName","customerEmail","amount","status","issuedAt","dueAt","paidAt","createdAt","updatedAt")
        read_only_fields = ("id","number","customerName","customerEmail","amount","issuedAt","dueAt","paidAt","createdAt","updatedAt")

class NotificationSerializer(serializers.ModelSerializer):
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    class Meta:
        model = Notification
        fields = ("id","title","message","type","read","createdAt")
        read_only_fields = fields

class ActivitySerializer(serializers.ModelSerializer):
    actorName = serializers.CharField(source="actor_name", read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    class Meta:
        model = ActivityEvent
        fields = ("id","actorName","action","target","createdAt","title","description")
        read_only_fields = fields
