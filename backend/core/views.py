from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import authenticate
from django.db.models import Sum, Count
from django.utils import timezone
from rest_framework import status, viewsets, filters
from rest_framework.permissions import IsAuthenticated, IsAdminUser, BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Product, Project, Order, Invoice, Notification, ActivityEvent
from .serializers import UserSerializer, ProductSerializer, ProjectSerializer, OrderSerializer, InvoiceSerializer, NotificationSerializer, ActivitySerializer

def percent_change(current, previous):
    if not previous: return 100.0 if current else 0.0
    return round(((current - previous) / previous) * 100, 1)

def record_activity(actor, action, target, title="", description=""):
    ActivityEvent.objects.create(actor_name=actor.name, action=action, target=target, title=title, description=description)

class DemoReadOnlyPermission(BasePermission):
    def has_permission(self, request, view):
        return not (request.user.is_authenticated and (request.user.email.lower().startswith("demo-") or request.user.role == "viewer") and request.method not in ("GET", "HEAD", "OPTIONS"))

class HealthView(APIView):
    permission_classes = []
    authentication_classes = []
    def get(self, request):
        return Response({"status":"ok","service":"vornex-console-api","timestamp":timezone.now().isoformat()})

class AuthLoginView(APIView):
    permission_classes = []
    authentication_classes = []
    def post(self, request):
        email = str(request.data.get("email","")).strip().lower()
        password = str(request.data.get("password",""))
        user = authenticate(request, email=email, password=password)
        if not user or not user.is_active or user.status != "active":
            return Response({"message":"Email or password is incorrect."}, status=status.HTTP_401_UNAUTHORIZED)
        refresh = RefreshToken.for_user(user)
        record_activity(user, "signed_in", "workspace", "Signed in", f"{user.name} signed in to the workspace.")
        return Response({"token":str(refresh.access_token),"user":UserSerializer(user).data})

class AuthSignupView(APIView):
    permission_classes = []
    authentication_classes = []
    def post(self, request):
        name = str(request.data.get("name", "")).strip()
        email = str(request.data.get("email", "")).strip().lower()
        password = str(request.data.get("password", ""))
        if len(name) < 2 or len(name) > 80 or len(password) < 10 or email.count("@") != 1 or "." not in email.split("@")[-1] or User.objects.filter(email=email).exists():
            return Response({"message":"Please enter a valid name and email, use a password with at least 10 characters, and choose an unused email."}, status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.create_user(email=email, password=password, name=name, role="viewer", status="active")
        refresh = RefreshToken.for_user(user)
        return Response({"token":str(refresh.access_token),"user":UserSerializer(user).data}, status=status.HTTP_201_CREATED)

class AuthMeView(APIView):
    permission_classes = [IsAuthenticated, DemoReadOnlyPermission]
    def get(self, request):
        return Response({"user":UserSerializer(request.user).data})
    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"user":serializer.data})

class BaseConsoleViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, DemoReadOnlyPermission]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = []
    ordering_fields = "__all__"
    ordering = "-updated_at"
    def perform_destroy(self, instance):
        label = str(instance)
        super().perform_destroy(instance)
        record_activity(self.request.user, "deleted", label, "Record deleted", f"{label} was removed.")

class ProductViewSet(BaseConsoleViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    search_fields = ["name","sku","description"]
    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.query_params.get("category")
        state = self.request.query_params.get("status")
        if category and category != "all": qs = qs.filter(category=category)
        if state and state != "all": qs = qs.filter(status=state)
        return qs
    def perform_create(self, serializer):
        product = serializer.save(sku=f"VN-{timezone.now():%y%m%d%H%M%S%f}")
        record_activity(self.request.user,"created",f"product {product.name}","Product created",f"{product.name} was added to the catalog.")
    def perform_update(self, serializer):
        product = serializer.save()
        record_activity(self.request.user,"updated",f"product {product.name}","Product updated",f"{product.name} details were updated.")

class ProjectViewSet(BaseConsoleViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    search_fields = ["name","client","owner_name"]
    def get_queryset(self):
        qs = super().get_queryset()
        state = self.request.query_params.get("status")
        return qs.filter(status=state) if state and state != "all" else qs
    def perform_create(self, serializer):
        project = serializer.save(owner_name=serializer.validated_data.get("owner_name") or self.request.user.name)
        record_activity(self.request.user,"created",f"project {project.name}","Project created",f"A project for {project.client} was created.")
    def perform_update(self, serializer):
        project = serializer.save()
        record_activity(self.request.user,"updated",f"project {project.name}","Project updated",f"{project.name} was updated.")

class OrderViewSet(BaseConsoleViewSet):
    queryset = Order.objects.all()
    ordering = "-placed_at"
    serializer_class = OrderSerializer
    http_method_names = ["get","patch","head","options"]
    search_fields = ["number","customer_name","customer_email"]
    def get_queryset(self):
        qs = super().get_queryset()
        state = self.request.query_params.get("status")
        payment = self.request.query_params.get("paymentStatus")
        if state and state != "all": qs = qs.filter(status=state)
        if payment and payment != "all": qs = qs.filter(payment_status=payment)
        return qs
    def perform_update(self, serializer):
        order = serializer.save()
        record_activity(self.request.user,"updated",f"order {order.number}","Order updated",f"{order.number} status was updated.")

class InvoiceViewSet(BaseConsoleViewSet):
    queryset = Invoice.objects.all()
    ordering = "-issued_at"
    serializer_class = InvoiceSerializer
    http_method_names = ["get","patch","head","options"]
    search_fields = ["number","customer_name","customer_email"]
    def get_queryset(self):
        qs = super().get_queryset()
        state = self.request.query_params.get("status")
        return qs.filter(status=state) if state and state != "all" else qs
    def perform_update(self, serializer):
        invoice = serializer.save()
        if invoice.status == "paid" and not invoice.paid_at:
            invoice.paid_at = timezone.now()
            invoice.save(update_fields=["paid_at"])
        record_activity(self.request.user,"updated",f"invoice {invoice.number}","Invoice updated",f"{invoice.number} status is now {invoice.status}.")

class UserViewSet(BaseConsoleViewSet):
    queryset = User.objects.all()
    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAuthenticated(), IsAdminUser(), DemoReadOnlyPermission()]
        return [IsAuthenticated(), DemoReadOnlyPermission()]
    serializer_class = UserSerializer
    search_fields = ["name","email"]
    http_method_names = ["get","post","patch","delete","head","options"]
    def get_queryset(self):
        qs = super().get_queryset()
        role = self.request.query_params.get("role")
        state = self.request.query_params.get("status")
        if role and role != "all": qs = qs.filter(role=role)
        if state and state != "all": qs = qs.filter(status=state)
        return qs
    def perform_create(self, serializer):
        user = serializer.save()
        user.set_unusable_password()
        user.is_active = user.status == "active"
        user.is_staff = user.role == "admin"
        user.save(update_fields=["password","is_active","is_staff"])
        record_activity(self.request.user,"created",f"user {user.email}","Team member added",f"{user.name} was added to the workspace.")
    def perform_update(self, serializer):
        if self.get_object().pk == self.request.user.pk and (serializer.validated_data.get("status", self.request.user.status) != "active" or serializer.validated_data.get("role", self.request.user.role) != "admin"):
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail":"You cannot remove your own administrator access or suspend your own account."})
        user = serializer.save()
        user.is_active = user.status == "active"
        user.is_staff = user.role == "admin"
        user.save(update_fields=["is_active","is_staff"])
        record_activity(self.request.user,"updated",f"user {user.email}","Team member updated",f"{user.name}'s account was updated.")
    def perform_destroy(self, instance):
        if instance.pk == self.request.user.pk:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail":"You cannot delete your own account."})
        super().perform_destroy(instance)

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
    def get_queryset(self):
        return super().get_queryset().order_by("-created_at")
    def create(self, request, *args, **kwargs):
        return Response(status=405)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request,*args,**kwargs)

class NotificationActionsView(APIView):
    permission_classes = [IsAuthenticated, DemoReadOnlyPermission]
    def post(self, request, notification_id=None, action=None):
        qs = Notification.objects.all()
        if action == "read-all":
            qs.update(read=True)
            return Response(status=204)
        item = qs.filter(pk=notification_id).first()
        if not item: return Response({"detail":"Not found."},status=404)
        item.read = True
        item.save(update_fields=["read"])
        return Response(status=204)

class DashboardOverviewView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        now = timezone.now()
        months = []
        revenue_by_month = []
        customer_series = []
        orders_by_day = []
        for offset in range(11,-1,-1):
            month_start = (now.replace(day=1) - timedelta(days=offset*30)).replace(day=1)
            month_end = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
            orders = Order.objects.filter(placed_at__gte=month_start,placed_at__lt=month_end)
            revenue = orders.filter(payment_status="paid").aggregate(v=Sum("total"))["v"] or Decimal("0")
            months.append({"label":month_start.strftime("%b"),"value":float(revenue)})
            revenue_by_month.append({"label":month_start.strftime("%b"),"value":float(revenue)})
            customer_count = User.objects.filter(status="active", created_at__gte=month_start, created_at__lt=month_end).exclude(role="admin").count()
            customer_series.append({"label":month_start.strftime("%b"),"value":customer_count})
        for offset in range(6,-1,-1):
            day = now.date() - timedelta(days=offset)
            amount = Order.objects.filter(placed_at__date=day).count()
            orders_by_day.append({"label":day.strftime("%a"),"value":amount})
        total_revenue = Order.objects.filter(payment_status="paid").aggregate(v=Sum("total"))["v"] or Decimal("0")
        total_orders = Order.objects.count()
        total_customers = User.objects.filter(status="active").exclude(role="admin").count()
        current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        previous_month = (current_month - timedelta(days=1)).replace(day=1)
        current_orders = Order.objects.filter(placed_at__gte=current_month).count()
        previous_orders = Order.objects.filter(placed_at__gte=previous_month, placed_at__lt=current_month).count()
        current_revenue = Order.objects.filter(placed_at__gte=current_month, payment_status="paid").aggregate(v=Sum("total"))["v"] or 0
        previous_revenue = Order.objects.filter(placed_at__gte=previous_month, placed_at__lt=current_month, payment_status="paid").aggregate(v=Sum("total"))["v"] or 0
        current_customers = User.objects.filter(status="active", role__in=["member","manager"], created_at__gte=current_month).count()
        previous_customers = User.objects.filter(status="active", role__in=["member","manager"], created_at__gte=previous_month, created_at__lt=current_month).count()
        kpis = [
            {"id":"revenue","label":"Revenue","value":float(total_revenue),"format":"currency","changePct":percent_change(current_revenue, previous_revenue),"series":months},
            {"id":"orders","label":"Orders","value":total_orders,"format":"number","changePct":percent_change(current_orders, previous_orders),"series":[{"label":x["label"],"value":x["value"]} for x in orders_by_day[-6:]]},
            {"id":"customers","label":"Customers","value":total_customers,"format":"number","changePct":percent_change(current_customers, previous_customers),"series":customer_series},
        ]
        return Response({"data":{
            "kpis":kpis,"revenueByMonth":revenue_by_month,"tuitionByMonth":[],
            "ordersByDay":orders_by_day,"trafficSources":[] ,
            "totalChildren":0,"childrenByMonth":[],"programCategories":[],"totalPrograms":0
        }})

class DashboardActivityView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        try:
            limit = int(request.query_params.get("limit",8))
        except (TypeError, ValueError):
            limit = 8
        limit = max(1, min(limit, 50))
        return Response({"data":ActivitySerializer(ActivityEvent.objects.order_by("-created_at")[:limit],many=True).data})

class AnalyticsOverviewView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        range_value = request.query_params.get("range","30d")
        days = {"7d":7,"30d":30,"90d":90}.get(range_value,30)
        start = timezone.now() - timedelta(days=days)
        daily = []
        for offset in range(days-1,-1,-1):
            day = (timezone.now()-timedelta(days=offset)).date()
            orders = Order.objects.filter(placed_at__date=day)
            daily.append({"date":day.isoformat(),"revenue":float(orders.filter(payment_status="paid").aggregate(v=Sum("total"))["v"] or 0),"orders":orders.count(),"visitors":0})
        total = Order.objects.filter(placed_at__gte=start)
        revenue = total.filter(payment_status="paid").aggregate(v=Sum("total"))["v"] or 0
        count = total.count()
        return Response({"data":{
            "range":range_value,"totals":{"revenue":float(revenue),"orders":count,"visitors":0,"conversionRate":0},
            "changes":{"revenue":0,"orders":0,"visitors":0,"conversionRate":0},"series":daily,
            "topPages":[],"topCountries":[]
        }})
