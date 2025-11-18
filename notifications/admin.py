"""
Admin configuration for notifications app.
"""

from django.contrib import admin
from .models import Device, Notification


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    """
    Admin for Device model.
    """
    list_display = ('user', 'platform', 'is_active', 'last_seen', 'created_at')
    list_filter = ('platform', 'is_active', 'created_at')
    search_fields = ('user__email', 'fcm_token')
    readonly_fields = ('created_at', 'updated_at', 'last_seen')
    date_hierarchy = 'created_at'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """
    Admin for Notification model.
    """
    list_display = ('title', 'user', 'sent_at', 'is_successful')
    list_filter = ('is_successful', 'sent_at')
    search_fields = ('user__email', 'title', 'body')
    readonly_fields = ('sent_at',)
    date_hierarchy = 'sent_at'
