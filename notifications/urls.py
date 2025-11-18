"""
URL patterns for the notifications app.
This app is primarily used on the firebase-auth branch.
"""

from django.urls import path
from .views import (
    DeviceRegistrationView,
    DeviceUnregistrationView,
    UserDevicesView,
    SendTestNotificationView,
    UserNotificationsView,
)

app_name = 'notifications'

urlpatterns = [
    # Device management
    path('devices/register/', DeviceRegistrationView.as_view(), name='device-register'),
    path('devices/unregister/', DeviceUnregistrationView.as_view(), name='device-unregister'),
    path('devices/', UserDevicesView.as_view(), name='user-devices'),

    # Notifications
    path('test/', SendTestNotificationView.as_view(), name='send-test'),
    path('history/', UserNotificationsView.as_view(), name='notification-history'),
]
