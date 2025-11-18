# Firebase Authentication & FCM Guide

This document describes the Firebase Authentication and Firebase Cloud Messaging (FCM) implementation in Prajatantra.

## Overview

The Firebase implementation provides:
- **Firebase Authentication** for Google, Facebook, Twitter, Phone, and Email login
- **Firebase Cloud Messaging** (FCM) for push notifications
- **Dual auth modes**: Session-based and JWT-based (similar to password-auth)

## Firebase Authentication Flow

### Client-Side (Mobile/Web App)

1. User authenticates with Firebase using any provider (Google, Facebook, Twitter, Phone, Email)
2. Firebase returns an **ID token**
3. Client sends ID token to your Django backend

### Server-Side (Django Backend)

1. Backend receives Firebase ID token
2. Verifies token using Firebase Admin SDK
3. Finds or creates local User account
4. Returns either:
   - **Session cookie** (for session auth), OR
   - **JWT tokens** (for JWT auth)

## Setup

### 1. Get Firebase Credentials

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing
3. Go to Project Settings → Service Accounts
4. Click "Generate New Private Key"
5. Download the JSON file

### 2. Configure Environment Variables

Add Firebase credentials to your `.env` file:

```env
FIREBASE_PROJECT_ID=your-firebase-project-id
FIREBASE_PRIVATE_KEY_ID=your-private-key-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nyour-private-key-here\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=firebase-adminsdk@your-project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your-client-id
FIREBASE_CLIENT_CERT_URL=https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk@yourproject.iam.gserviceaccount.com
```

**Note**: Make sure to escape newlines in the private key with `\n`.

### 3. Install Firebase SDK

```bash
pip install -r requirements.txt  # Includes firebase-admin
```

## API Endpoints

### Firebase Session Authentication

#### Login with Firebase (Session)
```http
POST /api/auth/firebase/session/login/
Content-Type: application/json

{
  "id_token": "firebase-id-token-from-client"
}
```

**Response**:
```json
{
  "detail": "Login successful.",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "firebase_uid": "firebase-user-id",
    "display_name": "John Doe",
    "phone_number": "+1234567890"
  }
}
```

#### Logout (Session)
```http
POST /api/auth/firebase/session/logout/
```

### Firebase JWT Authentication

#### Login with Firebase (JWT)
```http
POST /api/auth/firebase/jwt/login/
Content-Type: application/json

{
  "id_token": "firebase-id-token-from-client"
}
```

**Response**:
```json
{
  "detail": "Login successful.",
  "user": { ...user data... },
  "access": "jwt-access-token",
  "refresh": "jwt-refresh-token"
}
```

#### Refresh JWT Token
```http
POST /api/auth/firebase/jwt/refresh/
Content-Type: application/json

{
  "refresh": "jwt-refresh-token"
}
```

#### Logout (JWT)
```http
POST /api/auth/firebase/jwt/logout/
Authorization: Bearer {access-token}
Content-Type: application/json

{
  "refresh": "jwt-refresh-token"
}
```

## Firebase Cloud Messaging (FCM)

### Register Device for Push Notifications

```http
POST /api/notifications/devices/register/
Authorization: Bearer {token}
Content-Type: application/json

{
  "fcm_token": "device-fcm-token-from-firebase-sdk",
  "platform": "android"  // or "ios" or "web"
}
```

### Unregister Device

```http
POST /api/notifications/devices/unregister/
Authorization: Bearer {token}
Content-Type: application/json

{
  "fcm_token": "device-fcm-token"
}
```

### List User's Devices

```http
GET /api/notifications/devices/
Authorization: Bearer {token}
```

### Send Test Notification

```http
POST /api/notifications/test/
Authorization: Bearer {token}
Content-Type: application/json

{
  "title": "Test Notification",
  "body": "This is a test notification",
  "data": {
    "custom_key": "custom_value"
  }
}
```

### View Notification History

```http
GET /api/notifications/history/
Authorization: Bearer {token}
```

## Supported Authentication Providers

### Google Sign-In
- Includes YouTube (YouTube uses Google authentication)
- Email and profile information

### Facebook Login
- Email and profile information
- Requires Facebook App configuration

### Twitter Login
- Username and profile information
- Requires Twitter App configuration

### Phone Authentication
- SMS-based OTP verification
- Phone number stored in user profile

### Email/Password
- Email-based authentication via Firebase
- Password managed by Firebase (not Django)

## Implementation Details

### User Model

The User model includes a `firebase_uid` field:
```python
firebase_uid = models.CharField(max_length=128, unique=True, null=True, blank=True)
```

### Firebase Token Verification

The backend verifies Firebase ID tokens using the Firebase Admin SDK:

```python
from accounts.firebase_utils import verify_firebase_token

decoded_token = verify_firebase_token(id_token)
# Returns user info: uid, email, phone_number, display_name, etc.
```

### User Linking

- If a user exists with matching `firebase_uid`, that user is used
- If a user exists with matching `email`, Firebase UID is linked to that account
- Otherwise, a new user account is created

### Password Management

Users authenticated via Firebase have **unusable passwords** (cannot login with Django password auth). This is intentional - they should use Firebase for authentication.

## Testing

### Mock Firebase in Tests

```python
from unittest.mock import patch

@patch('accounts.firebase_utils.verify_firebase_token')
def test_firebase_login(self, mock_verify):
    mock_verify.return_value = {
        'uid': 'test-firebase-uid',
        'email': 'test@example.com',
        'name': 'Test User'
    }

    response = self.client.post(
        '/api/auth/firebase/session/login/',
        {'id_token': 'mock-token'}
    )

    assert response.status_code == 200
```

## Security Considerations

1. **Never expose Firebase credentials** in client code
2. **Always verify ID tokens** on the server
3. **Use HTTPS** in production
4. **Set token expiration** appropriately
5. **Revoke tokens** on logout when needed
6. **Validate FCM tokens** before storing
7. **Rate limit** authentication endpoints

## FCM Best Practices

1. **Update tokens** when they change
2. **Handle invalid tokens** (deactivate in database)
3. **Don't spam** users with notifications
4. **Provide opt-out** mechanisms
5. **Test on all platforms** (Android, iOS, Web)
6. **Monitor delivery rates**

## Troubleshooting

### "Invalid Firebase ID token"
- Token may be expired (check client-side token refresh)
- Firebase credentials not configured correctly
- Clock skew between client and server

### "Firebase not initialized"
- Check environment variables are set correctly
- Verify private key format (escaped newlines)
- Check Firebase Admin SDK is installed

### "No devices found"
- User hasn't registered any devices
- Devices may be deactivated due to invalid tokens
- Check device registration flow

### FCM notifications not received
- Verify FCM token is valid
- Check device is active in database
- Verify Firebase project configuration
- Check client-side FCM setup

## Migration from Password Auth

If migrating existing users from password auth to Firebase auth:

1. Users log in with Firebase
2. System matches by email
3. `firebase_uid` is added to existing account
4. User can now use both auth methods
5. (Optional) Disable password auth for that user

## Code Files

- `accounts/firebase_utils.py` - Firebase Admin SDK integration
- `accounts/firebase_views.py` - Firebase auth views
- `accounts/firebase_serializers.py` - Firebase serializers
- `accounts/firebase_urls.py` - Firebase URL patterns
- `notifications/models.py` - Device and Notification models
- `notifications/fcm_utils.py` - FCM utilities
- `notifications/views.py` - FCM endpoints
- `notifications/serializers.py` - FCM serializers

## Resources

- [Firebase Admin SDK Documentation](https://firebase.google.com/docs/admin/setup)
- [Firebase Authentication](https://firebase.google.com/docs/auth)
- [Firebase Cloud Messaging](https://firebase.google.com/docs/cloud-messaging)
- [Django REST Framework](https://www.django-rest-framework.org/)
