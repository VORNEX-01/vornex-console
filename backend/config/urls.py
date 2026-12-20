from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core.views import (
    AuthLoginView, AuthSignupView, AuthMeView, ProductViewSet, ProjectViewSet, OrderViewSet,
    InvoiceViewSet, UserViewSet, NotificationViewSet, NotificationActionsView,
    DashboardOverviewView, DashboardActivityView, AnalyticsOverviewView, HealthView,
)

router = DefaultRouter(trailing_slash=False)
router.register("products", ProductViewSet, basename="product")
router.register("projects", ProjectViewSet, basename="project")
router.register("orders", OrderViewSet, basename="order")
router.register("invoices", InvoiceViewSet, basename="invoice")
router.register("users", UserViewSet, basename="user")
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health", HealthView.as_view()),
    path("api/auth/login", AuthLoginView.as_view()),
    path("api/auth/signup", AuthSignupView.as_view()),
    path("api/auth/me", AuthMeView.as_view()),
    path("api/dashboard/overview", DashboardOverviewView.as_view()),
    path("api/dashboard/activity", DashboardActivityView.as_view()),
    path("api/analytics/overview", AnalyticsOverviewView.as_view()),
    path("api/notifications/read-all", NotificationActionsView.as_view(), {"action":"read-all"}),
    path("api/notifications/<str:notification_id>/read", NotificationActionsView.as_view(), {"action":"read"}),
    path("api/", include(router.urls)),
]
