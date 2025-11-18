"""
URL patterns for Firebase Authentication.
These URLs are only used on the firebase-auth branch.
"""

from django.urls import path
from .firebase_views import (
    FirebaseSessionLoginView,
    FirebaseSessionLogoutView,
    FirebaseJWTLoginView,
    FirebaseJWTLogoutView,
)
from .views import JWTRefreshView

app_name = 'firebase_auth'

urlpatterns = [
    # Firebase Session-based authentication
    path('session/login/', FirebaseSessionLoginView.as_view(), name='firebase-session-login'),
    path('session/logout/', FirebaseSessionLogoutView.as_view(), name='firebase-session-logout'),

    # Firebase JWT-based authentication
    path('jwt/login/', FirebaseJWTLoginView.as_view(), name='firebase-jwt-login'),
    path('jwt/refresh/', JWTRefreshView.as_view(), name='firebase-jwt-refresh'),  # Same as password-auth
    path('jwt/logout/', FirebaseJWTLogoutView.as_view(), name='firebase-jwt-logout'),
]
