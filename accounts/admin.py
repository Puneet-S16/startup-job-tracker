from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .forms import AdminLoginForm
from .models import FailedLogin, User

# The /admin/ log in page gets the same wrong-password limit as /login/ (issue #120).
admin.site.login_form = AdminLoginForm


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email", "first_name", "last_name", "is_staff", "date_joined")
    search_fields = ("email", "first_name", "last_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2")}),
    )


@admin.register(FailedLogin)
class FailedLoginAdmin(admin.ModelAdmin):
    """Wrong-password attempts (issue #120). To unlock someone: tick their rows, then "Delete selected failed logins"."""

    list_display = ("email", "ip", "created_at")
    search_fields = ("email", "ip")
    readonly_fields = ("email", "ip", "created_at")

    def has_add_permission(self, request):
        return False
