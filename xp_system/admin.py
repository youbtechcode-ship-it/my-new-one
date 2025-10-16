from django.contrib import admin
from .models import XPLog, XPLeaderboard


@admin.register(XPLog)
class XPLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'xp_amount', 'description', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('user__username', 'description')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'


@admin.register(XPLeaderboard)
class XPLeaderboardAdmin(admin.ModelAdmin):
    list_display = ('week_start', 'week_end', 'created_at', 'updated_at')
    list_filter = ('week_start', 'week_end')
    readonly_fields = ('created_at', 'updated_at', 'leaderboard_data')
    
    def has_add_permission(self, request):
        return False  # Leaderboards are auto-generated
