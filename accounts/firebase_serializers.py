"""
Serializers for Firebase Authentication.
This module is only used on the firebase-auth branch.
"""

from rest_framework import serializers
from .models import User


class FirebaseTokenSerializer(serializers.Serializer):
    """
    Serializer for Firebase ID token.
    """
    id_token = serializers.CharField(required=True, write_only=True)

    def validate_id_token(self, value):
        """
        Validate that the ID token is not empty.
        """
        if not value or not value.strip():
            raise serializers.ValidationError('Firebase ID token is required.')
        return value


class FirebaseUserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model with Firebase-specific fields.
    """

    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name', 'display_name',
            'phone_number', 'firebase_uid', 'full_name', 'is_active',
            'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'firebase_uid', 'created_at', 'updated_at', 'is_active')
