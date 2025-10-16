from django.contrib import admin
from .models import Ad, AdClick, AdImpression, AdCache


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'impressions', 'clicks', 'ctr', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'caption')
    readonly_fields = ('impressions', 'clicks', 'created_at', 'updated_at')
    
    def ctr(self, obj):
        return f"{obj.get_ctr():.2f}%"
    ctr.short_description = 'CTR'


@admin.register(AdClick)
class AdClickAdmin(admin.ModelAdmin):
    list_display = ('ad', 'user', 'clicked_at', 'ip_address')
    list_filter = ('clicked_at',)
    search_fields = ('ad__title', 'user__username', 'ip_address')
    readonly_fields = ('clicked_at',)


@admin.register(AdImpression)
class AdImpressionAdmin(admin.ModelAdmin):
    list_display = ('ad', 'user', 'shown_at')
    list_filter = ('shown_at',)
    search_fields = ('ad__title', 'user__username')
    readonly_fields = ('shown_at',)


@admin.register(AdCache)
class AdCacheAdmin(admin.ModelAdmin):
    list_display = ('user', 'last_updated', 'is_expired_status')
    search_fields = ('user__username',)
    readonly_fields = ('last_updated',)
    
    def is_expired_status(self, obj):
        return obj.is_expired()
    is_expired_status.short_description = 'Is Expired'
    is_expired_status.boolean = True