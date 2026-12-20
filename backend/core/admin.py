from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Product, Project, Order, Invoice, Notification, ActivityEvent

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email","name","role","status","is_staff")
    fieldsets = ((None, {"fields": ("email","password")}), ("Profile", {"fields": ("name","role","status","avatar_url")}), ("Permissions", {"fields": ("is_active","is_staff","is_superuser","groups","user_permissions")}))
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email","name","password1","password2")}),)
    search_fields = ("email","name")

for model in (Product, Project, Order, Invoice, Notification, ActivityEvent):
    admin.site.register(model)
