"""
Serializers for the notifications app.
"""

from rest_framework import serializers
from .models import Device, Notification


class DeviceSerializer(serializers.ModelSerializer):
    """
    Serializer for Device model.
    """

    class Meta:
        model = Device
        fields = ('id', 'fcm_token', 'platform', 'is_active', 'last_seen', 'created_at')
        read_only_fields = ('id', 'last_seen', 'created_at', 'is_active')

    def validate_fcm_token(self, value):
        """
        Validate FCM token format.
        """
        if not value or len(value) < 20:
            raise serializers.ValidationError('Invalid FCM token.')
        return value


class DeviceRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for device registration.
    """

    class Meta:
        model = Device
        fields = ('fcm_token', 'platform')

    def create(self, validated_data):
        """
        Create or update device token for the user.
        """
        user = self.context['request'].user
        fcm_token = validated_data['fcm_token']

        # Try to update existing device or create new one
        device, created = Device.objects.update_or_create(
            user=user,
            fcm_token=fcm_token,
            defaults={
                'platform': validated_data['platform'],
                'is_active': True,
            }
        )

        return device


class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer for Notification model.
    """

    class Meta:
        model = Notification
        fields = ('id', 'title', 'body', 'data', 'sent_at', 'is_successful')
        read_only_fields = ('id', 'sent_at', 'is_successful')


class SendNotificationSerializer(serializers.Serializer):
    """
    Serializer for sending a test notification.
    """

    title = serializers.CharField(max_length=255)
    body = serializers.CharField()
    data = serializers.JSONField(required=False, default=dict)
