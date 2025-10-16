from django.contrib import admin
from .models import Ad, AdClick


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'priority', 'impressions', 'clicks', 'created_at')
    list_filter = ('is_active', 'priority', 'created_at')
    search_fields = ('title', 'caption')
    readonly_fields = ('impressions', 'clicks', 'created_at', 'updated_at')
    
    actions = ['activate_ads', 'deactivate_ads']
    
    def activate_ads(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} ads activated.")
    activate_ads.short_description = "Activate selected ads"
    
    def deactivate_ads(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} ads deactivated.")
    deactivate_ads.short_description = "Deactivate selected ads"


@admin.register(AdClick)
class AdClickAdmin(admin.ModelAdmin):
    list_display = ('ad', 'user', 'clicked_at', 'ip_address')
    list_filter = ('clicked_at',)
    search_fields = ('ad__title', 'user__username', 'ip_address')
    readonly_fields = ('clicked_at',)
