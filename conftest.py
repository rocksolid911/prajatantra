"""
Pytest configuration and fixtures.
"""

import pytest
from rest_framework.test import APIClient
from accounts.models import User


@pytest.fixture
def api_client():
    """
    Return an API client for making requests.
    """
    return APIClient()


@pytest.fixture
def user_data():
    """
    Return sample user data for testing.
    """
    return {
        'email': 'test@example.com',
        'password': 'TestPass123!',
        'first_name': 'Test',
        'last_name': 'User',
        'display_name': 'Test User',
    }


@pytest.fixture
def create_user(db):
    """
    Factory fixture to create users.
    """
    def make_user(**kwargs):
        defaults = {
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'first_name': 'Test',
            'last_name': 'User',
        }
        defaults.update(kwargs)
        password = defaults.pop('password')
        user = User.objects.create_user(**defaults, password=password)
        return user
    return make_user


@pytest.fixture
def authenticated_client(api_client, create_user):
    """
    Return an authenticated API client.
    """
    user = create_user()
    api_client.force_authenticate(user=user)
    api_client.user = user
    return api_client
