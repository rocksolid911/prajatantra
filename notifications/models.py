"""
Models for the notifications app.
This app is primarily used on the firebase-auth branch for FCM notifications.
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Device(models.Model):
    """
    Model to store FCM device tokens for push notifications.
    """

    PLATFORM_CHOICES = [
        ('android', 'Android'),
        ('ios', 'iOS'),
        ('web', 'Web'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='devices',
        verbose_name=_('user')
    )
    fcm_token = models.CharField(_('FCM token'), max_length=255, unique=True)
    platform = models.CharField(_('platform'), max_length=10, choices=PLATFORM_CHOICES)
    is_active = models.BooleanField(_('active'), default=True)
    last_seen = models.DateTimeField(_('last seen'), auto_now=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('device')
        verbose_name_plural = _('devices')
        ordering = ['-last_seen']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['fcm_token']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.platform} ({self.fcm_token[:20]}...)"


class Notification(models.Model):
    """
    Model to store notification history.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('user')
    )
    title = models.CharField(_('title'), max_length=255)
    body = models.TextField(_('body'))
    data = models.JSONField(_('data'), default=dict, blank=True)
    sent_at = models.DateTimeField(_('sent at'), auto_now_add=True)
    is_successful = models.BooleanField(_('successful'), default=True)
    error_message = models.TextField(_('error message'), blank=True)

    class Meta:
        verbose_name = _('notification')
        verbose_name_plural = _('notifications')
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['user', '-sent_at']),
        ]

    def __str__(self):
        return f"{self.title} to {self.user.email}"
