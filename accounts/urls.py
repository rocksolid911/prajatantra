"""
URL patterns for the accounts app.
"""

from django.urls import path
from .views import (
    # Common views
    UserRegistrationView,
    UserProfileView,
    ChangePasswordView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    # Session views
    SessionLoginView,
    SessionLogoutView,
    # JWT views
    JWTLoginView,
    JWTRefreshView,
    JWTLogoutView,
)

app_name = 'accounts'

urlpatterns = [
    # Common authentication endpoints
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('me/', UserProfileView.as_view(), name='profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('forgot-password/', PasswordResetRequestView.as_view(), name='forgot-password'),
    path('reset-password/', PasswordResetConfirmView.as_view(), name='reset-password'),

    # Session-based authentication
    path('session/login/', SessionLoginView.as_view(), name='session-login'),
    path('session/logout/', SessionLogoutView.as_view(), name='session-logout'),

    # JWT-based authentication
    path('jwt/login/', JWTLoginView.as_view(), name='jwt-login'),
    path('jwt/refresh/', JWTRefreshView.as_view(), name='jwt-refresh'),
    path('jwt/logout/', JWTLogoutView.as_view(), name='jwt-logout'),
]
