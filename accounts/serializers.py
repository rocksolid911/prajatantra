"""
Serializers for the accounts app.
"""

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    """

    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name', 'display_name',
            'phone_number', 'full_name', 'is_active', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_active')


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    """

    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('email', 'password', 'password_confirm', 'first_name', 'last_name', 'display_name')

    def validate(self, attrs):
        """
        Validate that passwords match and meet requirements.
        """
        if attrs['password'] != attrs['password_confirm']:
            raise ValidationError({'password_confirm': 'Passwords do not match.'})

        # Validate password strength
        try:
            validate_password(attrs['password'])
        except DjangoValidationError as e:
            raise ValidationError({'password': list(e.messages)})

        return attrs

    def create(self, validated_data):
        """
        Create a new user.
        """
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        return user


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    """

    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        """
        Validate credentials and authenticate user.
        """
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(request=self.context.get('request'), username=email, password=password)

            if not user:
                raise ValidationError('Invalid email or password.')

            if not user.is_active:
                raise ValidationError('User account is disabled.')

            attrs['user'] = user
            return attrs
        else:
            raise ValidationError('Must include "email" and "password".')


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for password change.
    """

    old_password = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})
    new_password = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})
    new_password_confirm = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})

    def validate_old_password(self, value):
        """
        Validate that the old password is correct.
        """
        user = self.context['request'].user
        if not user.check_password(value):
            raise ValidationError('Old password is incorrect.')
        return value

    def validate(self, attrs):
        """
        Validate that new passwords match and meet requirements.
        """
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise ValidationError({'new_password_confirm': 'New passwords do not match.'})

        # Validate password strength
        try:
            validate_password(attrs['new_password'], user=self.context['request'].user)
        except DjangoValidationError as e:
            raise ValidationError({'new_password': list(e.messages)})

        return attrs

    def save(self):
        """
        Set the new password.
        """
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """
    Serializer for requesting password reset.
    """

    email = serializers.EmailField(required=True)

    def validate_email(self, value):
        """
        Validate that the email exists.
        """
        # Always return success to prevent email enumeration
        # But we'll store whether user exists for internal use
        try:
            user = User.objects.get(email=value, is_active=True)
            self.context['user'] = user
        except User.DoesNotExist:
            # Don't raise error to prevent email enumeration
            self.context['user'] = None

        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """
    Serializer for confirming password reset.
    """

    token = serializers.CharField(required=True)
    uid = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})
    new_password_confirm = serializers.CharField(required=True, write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        """
        Validate that passwords match and meet requirements.
        """
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise ValidationError({'new_password_confirm': 'Passwords do not match.'})

        # Validate password strength
        try:
            validate_password(attrs['new_password'])
        except DjangoValidationError as e:
            raise ValidationError({'new_password': list(e.messages)})

        return attrs
