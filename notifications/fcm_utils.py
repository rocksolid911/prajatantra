"""
FCM (Firebase Cloud Messaging) utilities.
This module is only used on the firebase-auth branch.
"""

from typing import List, Dict, Any, Optional
from firebase_admin import messaging
from accounts.firebase_utils import FirebaseConfig
from .models import Device, Notification


def send_fcm_notification(
    token: str,
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None
) -> bool:
    """
    Send a push notification to a single device using FCM.

    Args:
        token: FCM device token
        title: Notification title
        body: Notification body
        data: Optional data payload

    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure Firebase is initialized
        if not FirebaseConfig._initialized:
            FirebaseConfig.initialize()

        # Create notification message
        message = messaging.Message(
            notification=messaging.Notification(
                title=title,
                body=body,
            ),
            data=data or {},
            token=token,
        )

        # Send message
        response = messaging.send(message)
        return True

    except Exception as e:
        print(f"Error sending FCM notification: {e}")
        return False


def send_fcm_notification_to_user(
    user,
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None
) -> int:
    """
    Send a push notification to all devices of a user.

    Args:
        user: User instance
        title: Notification title
        body: Notification body
        data: Optional data payload

    Returns:
        Number of successfully sent notifications
    """
    # Get all active devices for the user
    devices = Device.objects.filter(user=user, is_active=True)

    successful_count = 0
    for device in devices:
        success = send_fcm_notification(device.fcm_token, title, body, data)

        # Create notification record
        Notification.objects.create(
            user=user,
            title=title,
            body=body,
            data=data or {},
            is_successful=success,
            error_message='' if success else 'Failed to send notification'
        )

        if success:
            successful_count += 1
        else:
            # Deactivate device if token is invalid
            device.is_active = False
            device.save()

    return successful_count


def send_fcm_notification_to_multiple_users(
    user_ids: List[int],
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None
) -> int:
    """
    Send a push notification to multiple users.

    Args:
        user_ids: List of user IDs
        title: Notification title
        body: Notification body
        data: Optional data payload

    Returns:
        Total number of successfully sent notifications
    """
    from accounts.models import User

    total_sent = 0
    users = User.objects.filter(id__in=user_ids)

    for user in users:
        sent_count = send_fcm_notification_to_user(user, title, body, data)
        total_sent += sent_count

    return total_sent


def send_fcm_notification_to_topic(
    topic: str,
    title: str,
    body: str,
    data: Optional[Dict[str, str]] = None
) -> bool:
    """
    Send a push notification to a topic.

    Args:
        topic: Topic name
        title: Notification title
        body: Notification body
        data: Optional data payload

    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure Firebase is initialized
        if not FirebaseConfig._initialized:
            FirebaseConfig.initialize()

        # Create notification message
        message = messaging.Message(
            notification=messaging.Notification(
                title=title,
                body=body,
            ),
            data=data or {},
            topic=topic,
        )

        # Send message
        response = messaging.send(message)
        return True

    except Exception as e:
        print(f"Error sending FCM notification to topic: {e}")
        return False
