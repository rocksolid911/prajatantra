"""
Firebase utilities for Firebase Authentication integration.
This module is only used on the firebase-auth branch.
"""

import json
import firebase_admin
from firebase_admin import auth, credentials
from django.conf import settings
from decouple import config
from typing import Optional, Dict, Any


class FirebaseConfig:
    """
    Firebase configuration and initialization.
    """
    _initialized = False

    @classmethod
    def initialize(cls):
        """
        Initialize Firebase Admin SDK with credentials from environment.
        """
        if cls._initialized:
            return

        try:
            # Get Firebase credentials from environment
            firebase_creds = {
                'type': 'service_account',
                'project_id': config('FIREBASE_PROJECT_ID', default=''),
                'private_key_id': config('FIREBASE_PRIVATE_KEY_ID', default=''),
                'private_key': config('FIREBASE_PRIVATE_KEY', default='').replace('\\n', '\n'),
                'client_email': config('FIREBASE_CLIENT_EMAIL', default=''),
                'client_id': config('FIREBASE_CLIENT_ID', default=''),
                'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                'token_uri': 'https://oauth2.googleapis.com/token',
                'auth_provider_x509_cert_url': 'https://www.googleapis.com/oauth2/v1/certs',
                'client_x509_cert_url': config('FIREBASE_CLIENT_CERT_URL', default=''),
            }

            # Initialize Firebase Admin SDK
            cred = credentials.Certificate(firebase_creds)
            firebase_admin.initialize_app(cred)
            cls._initialized = True

        except Exception as e:
            # If Firebase is not configured, skip initialization
            # This allows the password-auth branch to work without Firebase
            print(f"Firebase initialization skipped: {e}")
            pass


def verify_firebase_token(id_token: str) -> Optional[Dict[str, Any]]:
    """
    Verify a Firebase ID token and return the decoded token.

    Args:
        id_token: The Firebase ID token to verify

    Returns:
        The decoded token containing user information, or None if invalid

    Raises:
        firebase_admin.auth.InvalidIdTokenError: If the token is invalid
        firebase_admin.auth.ExpiredIdTokenError: If the token is expired
    """
    try:
        # Ensure Firebase is initialized
        if not FirebaseConfig._initialized:
            FirebaseConfig.initialize()

        # Verify the ID token
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token

    except auth.InvalidIdTokenError:
        raise ValueError('Invalid Firebase ID token')
    except auth.ExpiredIdTokenError:
        raise ValueError('Expired Firebase ID token')
    except Exception as e:
        raise ValueError(f'Error verifying Firebase token: {str(e)}')


def get_user_from_firebase_token(id_token: str) -> Dict[str, Any]:
    """
    Verify Firebase token and extract user information.

    Args:
        id_token: The Firebase ID token

    Returns:
        Dictionary containing user information:
        - uid: Firebase user ID
        - email: User's email (if available)
        - phone_number: User's phone number (if available)
        - display_name: User's display name (if available)
        - email_verified: Whether email is verified

    Raises:
        ValueError: If token is invalid
    """
    decoded_token = verify_firebase_token(id_token)

    return {
        'uid': decoded_token.get('uid'),
        'email': decoded_token.get('email'),
        'phone_number': decoded_token.get('phone_number'),
        'display_name': decoded_token.get('name'),
        'email_verified': decoded_token.get('email_verified', False),
        'provider': decoded_token.get('firebase', {}).get('sign_in_provider'),
    }


def revoke_firebase_tokens(firebase_uid: str):
    """
    Revoke all refresh tokens for a Firebase user.
    This forces the user to re-authenticate.

    Args:
        firebase_uid: The Firebase user ID
    """
    try:
        if not FirebaseConfig._initialized:
            FirebaseConfig.initialize()

        auth.revoke_refresh_tokens(firebase_uid)
    except Exception as e:
        # Log error but don't fail
        print(f"Error revoking Firebase tokens: {e}")
        pass
