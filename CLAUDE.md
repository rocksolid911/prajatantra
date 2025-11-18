# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Prajatantra** is a production-ready Django REST Framework backend with dual authentication implementations across two Git branches:

- **password-auth branch**: Classic email + password authentication with Session and JWT support
- **firebase-auth branch**: Firebase Authentication with FCM notifications

This is a well-structured, tested, and documented Django application designed for modern web and mobile applications.

## Project Structure

```
prajatantra/
├── config/              # Django project settings and configuration
│   ├── settings.py      # Main settings (uses environment variables)
│   ├── urls.py          # Root URL configuration
│   └── wsgi.py          # WSGI application entry point
├── accounts/            # User authentication and profile management
│   ├── models.py        # Custom User model (email-based)
│   ├── serializers.py   # DRF serializers for auth endpoints
│   ├── views.py         # Authentication views (Session + JWT)
│   ├── urls.py          # Auth API endpoints
│   ├── admin.py         # Django admin configuration
│   └── tests.py         # Comprehensive pytest test suite
├── notifications/       # Notifications app (FCM on firebase-auth branch)
├── core/                # Shared utilities and helpers
├── requirements.txt     # Python dependencies
├── manage.py            # Django management script
├── Dockerfile           # Docker image configuration
├── docker-compose.yml   # Docker Compose for local development
├── pytest.ini           # Pytest configuration
├── conftest.py          # Pytest fixtures
├── .env.example         # Environment variable template
├── README.md            # Comprehensive documentation
└── DOCKER_DEPLOYMENT.md # Docker deployment guide
```

## Tech Stack

- **Framework**: Django 5.0.1 with Django REST Framework 3.14.0
- **Database**: PostgreSQL (configured via environment variables)
- **Authentication**:
  - Session-based (Django sessions + DRF SessionAuthentication)
  - JWT-based (djangorestframework-simplejwt)
- **API Documentation**: drf-spectacular (Swagger/OpenAPI)
- **Testing**: pytest with pytest-django
- **Production Server**: Gunicorn
- **Containerization**: Docker & Docker Compose

## Development Commands

### Setup and Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your configuration

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Database Operations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Django shell
python manage.py shell

# Database shell
python manage.py dbshell
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest accounts/tests.py

# Run specific test class
pytest accounts/tests.py::TestUserRegistration
```

### Docker

```bash
# Start all services
docker-compose up -d

# Run migrations in Docker
docker-compose exec web python manage.py migrate

# View logs
docker-compose logs -f web

# Stop services
docker-compose down
```

## Architecture Notes

### Authentication System

The project implements **dual authentication** to support different client types:

1. **Session Authentication** (`/api/auth/session/*`):
   - Suitable for web browsers
   - Uses HTTP-only cookies
   - Django session backend
   - CSRF protection enabled

2. **JWT Authentication** (`/api/auth/jwt/*`):
   - Suitable for mobile apps and external clients
   - Bearer token in Authorization header
   - Access tokens (15 min) + Refresh tokens (7 days)
   - Token blacklisting on logout

### Custom User Model

- Located in `accounts/models.py`
- Extends `AbstractUser`
- Uses **email** as the primary identifier (no username)
- Additional fields: `phone_number`, `display_name`, `created_at`, `updated_at`
- Configured as `AUTH_USER_MODEL = 'accounts.User'` in settings

### API Endpoints

All API endpoints are prefixed with `/api/`:

**Common Auth Endpoints:**
- `POST /api/auth/register/` - User registration
- `GET /api/auth/me/` - Get current user profile
- `PATCH /api/auth/me/` - Update user profile
- `POST /api/auth/change-password/` - Change password
- `POST /api/auth/forgot-password/` - Request password reset
- `POST /api/auth/reset-password/` - Confirm password reset

**Session Auth:**
- `POST /api/auth/session/login/` - Login with session
- `POST /api/auth/session/logout/` - Logout (destroy session)

**JWT Auth:**
- `POST /api/auth/jwt/login/` - Login with JWT
- `POST /api/auth/jwt/refresh/` - Refresh access token
- `POST /api/auth/jwt/logout/` - Logout (blacklist token)

**Documentation:**
- `/api/docs/` - Swagger UI
- `/api/redoc/` - ReDoc
- `/api/schema/` - OpenAPI schema

### Environment Configuration

All sensitive configuration is managed via environment variables (see `.env.example`):
- Database credentials
- Secret key
- Debug mode
- Allowed hosts
- CORS settings
- Email configuration

### Security Features

- Strong password validation (min 8 characters)
- Email-based authentication
- HTTPS-only cookies in production
- CSRF protection
- Rate limiting on auth endpoints
- Token blacklisting for JWT
- Secure session configuration
- Password reset with time-limited tokens

### Testing Strategy

Comprehensive test suite using pytest:
- User model tests
- Registration flow tests
- Session authentication tests
- JWT authentication tests
- Profile management tests
- Password change/reset tests
- Both authentication methods verified for protected endpoints

## Branch Strategy

### password-auth (Current Branch)
- Classic Django authentication
- Email + password login
- Session and JWT support
- No external auth dependencies

### firebase-auth (Separate Branch)
- Firebase Authentication integration
- Support for Google, Facebook, Twitter, Phone, Email
- Firebase Cloud Messaging (FCM) for push notifications
- Firebase Admin SDK
- Device token management

## Code Style and Patterns

- **Views**: Class-based views and DRF ViewSets
- **Serializers**: Comprehensive validation and error handling
- **Testing**: pytest with fixtures and parametrization
- **Documentation**: Docstrings and drf-spectacular schema decorators
- **Configuration**: Environment variables via python-decouple
- **Security**: Following Django and DRF best practices

## Important Files

- `config/settings.py` - All Django configuration
- `accounts/models.py` - Custom User model
- `accounts/views.py` - All authentication views
- `accounts/serializers.py` - API serializers with validation
- `accounts/tests.py` - Comprehensive test suite
- `requirements.txt` - All Python dependencies
- `.env.example` - Environment variable template
- `docker-compose.yml` - Local development setup

## Common Tasks

### Adding a New App
```bash
python manage.py startapp <app_name>
# Add to INSTALLED_APPS in config/settings.py
# Create models, views, serializers, URLs
# Write tests
```

### Adding a New API Endpoint
1. Define serializer in `serializers.py`
2. Create view in `views.py` (with @extend_schema decorator)
3. Add URL pattern in `urls.py`
4. Write tests in `tests.py`
5. Run tests: `pytest`

### Modifying the User Model
1. Update `accounts/models.py`
2. Create migration: `python manage.py makemigrations`
3. Review migration file
4. Apply migration: `python manage.py migrate`
5. Update serializers and tests as needed

## Production Deployment

See `DOCKER_DEPLOYMENT.md` for detailed deployment instructions.

Key production settings:
- `DEBUG=False`
- Strong `SECRET_KEY`
- Proper `ALLOWED_HOSTS`
- HTTPS enforcement
- Secure cookie settings
- Production database
- Gunicorn with multiple workers

## Troubleshooting

### Database Issues
- Ensure PostgreSQL is running
- Check database credentials in `.env`
- Verify migrations are applied: `python manage.py migrate`

### Authentication Issues
- Check if user is active (`is_active=True`)
- Verify email is correct (case-sensitive)
- For JWT: Check token expiry
- For Session: Check CSRF token

### Docker Issues
- Rebuild containers: `docker-compose up -d --build`
- Check logs: `docker-compose logs -f web`
- Clean restart: `docker-compose down -v && docker-compose up -d --build`
