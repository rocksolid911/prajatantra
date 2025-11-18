"""
Tests for the accounts app.
"""

import pytest
from django.urls import reverse
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User


@pytest.mark.django_db
class TestUserModel:
    """Tests for the User model."""

    def test_create_user(self):
        """Test creating a user with email and password."""
        user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123!'
        )
        assert user.email == 'test@example.com'
        assert user.check_password('TestPass123!')
        assert user.is_active
        assert not user.is_staff
        assert not user.is_superuser

    def test_create_superuser(self):
        """Test creating a superuser."""
        user = User.objects.create_superuser(
            email='admin@example.com',
            password='AdminPass123!'
        )
        assert user.email == 'admin@example.com'
        assert user.is_active
        assert user.is_staff
        assert user.is_superuser

    def test_email_required(self):
        """Test that email is required."""
        with pytest.raises(ValueError):
            User.objects.create_user(email='', password='TestPass123!')


@pytest.mark.django_db
class TestUserRegistration:
    """Tests for user registration."""

    def test_register_user_success(self, api_client, user_data):
        """Test successful user registration."""
        url = reverse('accounts:register')
        data = user_data.copy()
        data['password_confirm'] = data['password']

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        assert 'email' in response.data
        assert response.data['email'] == user_data['email']
        assert User.objects.filter(email=user_data['email']).exists()

    def test_register_user_password_mismatch(self, api_client, user_data):
        """Test registration with mismatched passwords."""
        url = reverse('accounts:register')
        data = user_data.copy()
        data['password_confirm'] = 'DifferentPass123!'

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not User.objects.filter(email=user_data['email']).exists()

    def test_register_user_weak_password(self, api_client, user_data):
        """Test registration with weak password."""
        url = reverse('accounts:register')
        data = user_data.copy()
        data['password'] = '123'
        data['password_confirm'] = '123'

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not User.objects.filter(email=user_data['email']).exists()

    def test_register_duplicate_email(self, api_client, user_data, create_user):
        """Test registration with duplicate email."""
        create_user(email=user_data['email'])

        url = reverse('accounts:register')
        data = user_data.copy()
        data['password_confirm'] = data['password']

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestSessionAuthentication:
    """Tests for session-based authentication."""

    def test_session_login_success(self, api_client, create_user):
        """Test successful session login."""
        user = create_user()
        url = reverse('accounts:session-login')
        data = {
            'email': user.email,
            'password': 'TestPass123!'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'user' in response.data
        assert response.data['user']['email'] == user.email

    def test_session_login_invalid_credentials(self, api_client, create_user):
        """Test session login with invalid credentials."""
        user = create_user()
        url = reverse('accounts:session-login')
        data = {
            'email': user.email,
            'password': 'WrongPassword!'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_session_logout_success(self, authenticated_client):
        """Test successful session logout."""
        url = reverse('accounts:session-logout')

        response = authenticated_client.post(url, format='json')

        assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
class TestJWTAuthentication:
    """Tests for JWT-based authentication."""

    def test_jwt_login_success(self, api_client, create_user):
        """Test successful JWT login."""
        user = create_user()
        url = reverse('accounts:jwt-login')
        data = {
            'email': user.email,
            'password': 'TestPass123!'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert 'user' in response.data

    def test_jwt_login_invalid_credentials(self, api_client, create_user):
        """Test JWT login with invalid credentials."""
        user = create_user()
        url = reverse('accounts:jwt-login')
        data = {
            'email': user.email,
            'password': 'WrongPassword!'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_jwt_refresh_success(self, api_client, create_user):
        """Test successful JWT token refresh."""
        user = create_user()
        refresh = RefreshToken.for_user(user)

        url = reverse('accounts:jwt-refresh')
        data = {'refresh': str(refresh)}

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data

    def test_jwt_logout_success(self, api_client, create_user):
        """Test successful JWT logout."""
        user = create_user()
        refresh = RefreshToken.for_user(user)

        api_client.force_authenticate(user=user)
        url = reverse('accounts:jwt-logout')
        data = {'refresh': str(refresh)}

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
class TestUserProfile:
    """Tests for user profile endpoints."""

    def test_get_profile_authenticated(self, authenticated_client):
        """Test getting profile when authenticated."""
        url = reverse('accounts:profile')

        response = authenticated_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert 'email' in response.data
        assert response.data['email'] == authenticated_client.user.email

    def test_get_profile_unauthenticated(self, api_client):
        """Test getting profile when not authenticated."""
        url = reverse('accounts:profile')

        response = api_client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_profile_authenticated(self, authenticated_client):
        """Test updating profile when authenticated."""
        url = reverse('accounts:profile')
        data = {'first_name': 'Updated', 'last_name': 'Name'}

        response = authenticated_client.patch(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['first_name'] == 'Updated'
        assert response.data['last_name'] == 'Name'

    def test_profile_with_session_auth(self, api_client, create_user):
        """Test accessing profile with session authentication."""
        user = create_user()
        api_client.force_login(user)

        url = reverse('accounts:profile')
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user.email

    def test_profile_with_jwt_auth(self, api_client, create_user):
        """Test accessing profile with JWT authentication."""
        user = create_user()
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')

        url = reverse('accounts:profile')
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user.email


@pytest.mark.django_db
class TestPasswordManagement:
    """Tests for password change and reset."""

    def test_change_password_success(self, authenticated_client):
        """Test successful password change."""
        url = reverse('accounts:change-password')
        data = {
            'old_password': 'TestPass123!',
            'new_password': 'NewTestPass123!',
            'new_password_confirm': 'NewTestPass123!'
        }

        response = authenticated_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK

        # Verify new password works
        authenticated_client.user.refresh_from_db()
        assert authenticated_client.user.check_password('NewTestPass123!')

    def test_change_password_wrong_old_password(self, authenticated_client):
        """Test password change with wrong old password."""
        url = reverse('accounts:change-password')
        data = {
            'old_password': 'WrongPassword!',
            'new_password': 'NewTestPass123!',
            'new_password_confirm': 'NewTestPass123!'
        }

        response = authenticated_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_change_password_mismatch(self, authenticated_client):
        """Test password change with mismatched new passwords."""
        url = reverse('accounts:change-password')
        data = {
            'old_password': 'TestPass123!',
            'new_password': 'NewTestPass123!',
            'new_password_confirm': 'DifferentPass123!'
        }

        response = authenticated_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_forgot_password_request(self, api_client, create_user):
        """Test password reset request."""
        user = create_user()
        url = reverse('accounts:forgot-password')
        data = {'email': user.email}

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK

    def test_forgot_password_nonexistent_email(self, api_client):
        """Test password reset request for nonexistent email."""
        url = reverse('accounts:forgot-password')
        data = {'email': 'nonexistent@example.com'}

        response = api_client.post(url, data, format='json')

        # Should still return 200 to prevent email enumeration
        assert response.status_code == status.HTTP_200_OK

    def test_reset_password_success(self, api_client, create_user):
        """Test successful password reset."""
        user = create_user()
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        url = reverse('accounts:reset-password')
        data = {
            'token': token,
            'uid': uid,
            'new_password': 'NewTestPass123!',
            'new_password_confirm': 'NewTestPass123!'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK

        # Verify new password works
        user.refresh_from_db()
        assert user.check_password('NewTestPass123!')

    def test_reset_password_invalid_token(self, api_client, create_user):
        """Test password reset with invalid token."""
        user = create_user()
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        url = reverse('accounts:reset-password')
        data = {
            'token': 'invalid-token',
            'uid': uid,
            'new_password': 'NewTestPass123!',
            'new_password_confirm': 'NewTestPass123!'
        }

        response = api_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
