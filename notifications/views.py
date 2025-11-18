"""
Views for the notifications app.
This app is primarily used on the firebase-auth branch for FCM notifications.
"""

from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import Device, Notification
from .serializers import (
    DeviceSerializer,
    DeviceRegistrationSerializer,
    NotificationSerializer,
    SendNotificationSerializer,
)
from .fcm_utils import send_fcm_notification_to_user


class DeviceRegistrationView(APIView):
    """
    Register a device for push notifications.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Register device for push notifications",
        description="Register or update an FCM device token for the authenticated user.",
        request=DeviceRegistrationSerializer,
        responses={
            201: OpenApiResponse(response=DeviceSerializer, description="Device registered"),
            400: OpenApiResponse(description="Validation error"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def post(self, request):
        serializer = DeviceRegistrationSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        device = serializer.save()

        return Response(
            DeviceSerializer(device).data,
            status=status.HTTP_201_CREATED
        )


class DeviceUnregistrationView(APIView):
    """
    Unregister a device from push notifications.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Unregister device",
        description="Deactivate or remove an FCM device token.",
        request={'fcm_token': 'string'},
        responses={
            200: OpenApiResponse(description="Device unregistered"),
            404: OpenApiResponse(description="Device not found"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def post(self, request):
        fcm_token = request.data.get('fcm_token')

        if not fcm_token:
            return Response(
                {'detail': 'FCM token is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            device = Device.objects.get(user=request.user, fcm_token=fcm_token)
            device.is_active = False
            device.save()

            return Response(
                {'detail': 'Device unregistered successfully.'},
                status=status.HTTP_200_OK
            )

        except Device.DoesNotExist:
            return Response(
                {'detail': 'Device not found.'},
                status=status.HTTP_404_NOT_FOUND
            )


class UserDevicesView(generics.ListAPIView):
    """
    List all devices for the authenticated user.
    """
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Device.objects.filter(user=self.request.user)

    @extend_schema(
        summary="List user devices",
        description="Get all registered devices for the authenticated user.",
        responses={
            200: OpenApiResponse(response=DeviceSerializer(many=True), description="List of devices"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class SendTestNotificationView(APIView):
    """
    Send a test push notification to the authenticated user's devices.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Send test notification",
        description="Send a test push notification to all active devices of the authenticated user.",
        request=SendNotificationSerializer,
        responses={
            200: OpenApiResponse(description="Notification sent"),
            400: OpenApiResponse(description="Validation error"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def post(self, request):
        serializer = SendNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Send notification to all user's devices
            sent_count = send_fcm_notification_to_user(
                user=request.user,
                title=serializer.validated_data['title'],
                body=serializer.validated_data['body'],
                data=serializer.validated_data.get('data', {})
            )

            if sent_count > 0:
                return Response(
                    {
                        'detail': f'Notification sent to {sent_count} device(s).',
                        'sent_count': sent_count
                    },
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {'detail': 'No active devices found or notification failed.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        except Exception as e:
            return Response(
                {'detail': f'Error sending notification: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserNotificationsView(generics.ListAPIView):
    """
    List notification history for the authenticated user.
    """
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @extend_schema(
        summary="List user notifications",
        description="Get notification history for the authenticated user.",
        responses={
            200: OpenApiResponse(response=NotificationSerializer(many=True), description="List of notifications"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
