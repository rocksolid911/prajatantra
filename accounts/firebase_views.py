"""
Views for Firebase Authentication.
This module is only used on the firebase-auth branch.
"""

from django.contrib.auth import login, logout
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import User
from .firebase_serializers import FirebaseTokenSerializer, FirebaseUserSerializer
from .firebase_utils import get_user_from_firebase_token, revoke_firebase_tokens


class FirebaseSessionLoginView(APIView):
    """
    Login with Firebase ID token using session authentication.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Firebase session login",
        description="Login with Firebase ID token, creates a session cookie.",
        request=FirebaseTokenSerializer,
        responses={
            200: OpenApiResponse(response=FirebaseUserSerializer, description="Login successful"),
            400: OpenApiResponse(description="Invalid Firebase token"),
        },
    )
    def post(self, request):
        serializer = FirebaseTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Verify Firebase token and get user info
            firebase_user = get_user_from_firebase_token(serializer.validated_data['id_token'])

            # Find or create local user
            user = self._get_or_create_user(firebase_user)

            # Create session
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            return Response(
                {
                    'detail': 'Login successful.',
                    'user': FirebaseUserSerializer(user).data
                },
                status=status.HTTP_200_OK
            )

        except ValueError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'detail': 'Authentication failed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

    def _get_or_create_user(self, firebase_user):
        """
        Get or create a local user from Firebase user data.
        """
        firebase_uid = firebase_user['uid']

        # Try to find existing user by firebase_uid
        try:
            user = User.objects.get(firebase_uid=firebase_uid)
            # Update user info from Firebase
            self._update_user_from_firebase(user, firebase_user)
            return user
        except User.DoesNotExist:
            pass

        # Try to find existing user by email
        email = firebase_user.get('email')
        if email:
            try:
                user = User.objects.get(email=email)
                # Link Firebase UID to existing user
                user.firebase_uid = firebase_uid
                self._update_user_from_firebase(user, firebase_user)
                return user
            except User.DoesNotExist:
                pass

        # Create new user
        user = User.objects.create(
            email=email or f"{firebase_uid}@firebase.user",
            firebase_uid=firebase_uid,
            display_name=firebase_user.get('display_name', ''),
            phone_number=firebase_user.get('phone_number', ''),
            is_active=True,
        )
        # Set unusable password since auth is via Firebase
        user.set_unusable_password()
        user.save()

        return user

    def _update_user_from_firebase(self, user, firebase_user):
        """
        Update local user with data from Firebase.
        """
        updated = False

        if firebase_user.get('display_name') and not user.display_name:
            user.display_name = firebase_user['display_name']
            updated = True

        if firebase_user.get('phone_number') and not user.phone_number:
            user.phone_number = firebase_user['phone_number']
            updated = True

        if updated:
            user.save()


class FirebaseSessionLogoutView(APIView):
    """
    Logout from Firebase session.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Firebase session logout",
        description="Logout and destroy the session cookie. Optionally revoke Firebase tokens.",
        responses={
            200: OpenApiResponse(description="Logout successful"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def post(self, request):
        # Optionally revoke Firebase refresh tokens
        if hasattr(request.user, 'firebase_uid') and request.user.firebase_uid:
            try:
                revoke_firebase_tokens(request.user.firebase_uid)
            except Exception:
                pass  # Continue logout even if Firebase revocation fails

        logout(request)
        return Response({'detail': 'Logout successful.'}, status=status.HTTP_200_OK)


class FirebaseJWTLoginView(APIView):
    """
    Login with Firebase ID token using JWT authentication.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Firebase JWT login",
        description="Login with Firebase ID token, returns JWT access and refresh tokens.",
        request=FirebaseTokenSerializer,
        responses={
            200: OpenApiResponse(description="Login successful, tokens returned"),
            400: OpenApiResponse(description="Invalid Firebase token"),
        },
    )
    def post(self, request):
        serializer = FirebaseTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Verify Firebase token and get user info
            firebase_user = get_user_from_firebase_token(serializer.validated_data['id_token'])

            # Find or create local user
            login_view = FirebaseSessionLoginView()
            user = login_view._get_or_create_user(firebase_user)

            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    'detail': 'Login successful.',
                    'user': FirebaseUserSerializer(user).data,
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                },
                status=status.HTTP_200_OK
            )

        except ValueError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'detail': 'Authentication failed.'},
                status=status.HTTP_400_BAD_REQUEST
            )


class FirebaseJWTLogoutView(APIView):
    """
    Logout by blacklisting the refresh token and optionally revoking Firebase tokens.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Firebase JWT logout",
        description="Logout by blacklisting the refresh token and optionally revoking Firebase tokens.",
        request={'refresh': 'string'},
        responses={
            200: OpenApiResponse(description="Logout successful"),
            400: OpenApiResponse(description="Invalid token"),
            401: OpenApiResponse(description="Unauthorized"),
        },
    )
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response(
                    {'detail': 'Refresh token is required.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Blacklist the refresh token
            token = RefreshToken(refresh_token)
            token.blacklist()

            # Optionally revoke Firebase refresh tokens
            if hasattr(request.user, 'firebase_uid') and request.user.firebase_uid:
                try:
                    revoke_firebase_tokens(request.user.firebase_uid)
                except Exception:
                    pass  # Continue logout even if Firebase revocation fails

            return Response({'detail': 'Logout successful.'}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {'detail': 'Invalid token.'},
                status=status.HTTP_400_BAD_REQUEST
            )
