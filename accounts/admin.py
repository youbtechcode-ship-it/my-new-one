from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("YouBGram", {"fields": ("xp", "level", "last_activity", "device_count")}),
    )
    list_display = ("username", "email", "is_active", "is_staff", "xp", "level")
    search_fields = ("username", "email")
