# Prajatantra - Django REST Framework Backend

> **Branch: password-auth**
> This branch implements classic email + password authentication with both Session and JWT support.

A production-ready Django REST Framework backend with dual authentication mechanisms (Session-based and JWT-based), PostgreSQL database, comprehensive API documentation, and Docker support.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Authentication Flow](#authentication-flow)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Docker Deployment](#docker-deployment)
- [API Endpoints](#api-endpoints)

## Features

- **Dual Authentication System**:
  - Session-based authentication for browser/web clients
  - JWT-based authentication for mobile/external clients
- **Custom User Model** with email as primary identifier
- **Comprehensive User Management**:
  - User registration
  - User profile management
  - Password change
  - Password reset via email
- **Security Features**:
  - Strong password validation
  - HTTPS-only cookies in production
  - CSRF protection
  - Rate limiting
  - Token blacklisting for JWT logout
- **API Documentation** with Swagger UI and ReDoc
- **PostgreSQL Database**
- **Docker Support** for easy deployment
- **Comprehensive Test Suite** with pytest

## Tech Stack

- **Backend**: Django 5.0.1, Django REST Framework 3.14.0
- **Database**: PostgreSQL
- **Authentication**:
  - django-rest-framework-simplejwt (JWT)
  - Django sessions (Session auth)
- **API Documentation**: drf-spectacular
- **Testing**: pytest, pytest-django
- **Production Server**: Gunicorn

## Project Structure

```
prajatantra/
├── config/              # Django settings and main URLs
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/            # User authentication and management
│   ├── models.py        # Custom User model
│   ├── serializers.py   # API serializers
│   ├── views.py         # Authentication views
│   ├── urls.py          # Auth endpoints
│   ├── admin.py         # Admin configuration
│   └── tests.py         # Comprehensive tests
├── notifications/       # Notifications app (skeleton)
├── core/                # Shared utilities
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
└── .env.example
```

## Authentication Flow

### Session-Based Authentication (for Web Clients)

1. **Login**: POST to `/api/auth/session/login/` with email and password
   - Returns user data
   - Sets session cookie automatically
2. **Authenticated Requests**: Session cookie sent automatically by browser
3. **Logout**: POST to `/api/auth/session/logout/`

### JWT-Based Authentication (for Mobile/API Clients)

1. **Login**: POST to `/api/auth/jwt/login/` with email and password
   - Returns access token (15 min expiry) and refresh token (7 days expiry)
2. **Authenticated Requests**: Include `Authorization: Bearer <access_token>` header
3. **Refresh Token**: POST to `/api/auth/jwt/refresh/` with refresh token
   - Returns new access token
4. **Logout**: POST to `/api/auth/jwt/logout/` with refresh token
   - Blacklists the refresh token

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- pip or poetry

### Setup Without Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd prajatantra
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and secret key
   ```

5. **Set up PostgreSQL database**
   ```bash
   # Create database
   createdb prajatantra
   # Or use psql
   psql -U postgres -c "CREATE DATABASE prajatantra;"
   ```

6. **Run migrations**
   ```bash
   python manage.py migrate
   ```

7. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

## Running the Application

### Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

### Production Server (Gunicorn)

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=. --cov-report=html

# Run specific test file
pytest accounts/tests.py

# Run specific test class
pytest accounts/tests.py::TestUserRegistration

# Run specific test
pytest accounts/tests.py::TestUserRegistration::test_register_user_success
```

## Docker Deployment

See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for detailed Docker deployment instructions.

Quick start with Docker:

```bash
# Build and start containers
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# View logs
docker-compose logs -f web
```

## API Endpoints

### Common Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register/` | Register a new user | No |
| GET | `/api/auth/me/` | Get current user profile | Yes |
| PATCH | `/api/auth/me/` | Update user profile | Yes |
| POST | `/api/auth/change-password/` | Change password | Yes |
| POST | `/api/auth/forgot-password/` | Request password reset | No |
| POST | `/api/auth/reset-password/` | Confirm password reset | No |

### Session-Based Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/session/login/` | Login with session | No |
| POST | `/api/auth/session/logout/` | Logout (destroy session) | Yes |

### JWT-Based Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/jwt/login/` | Login with JWT | No |
| POST | `/api/auth/jwt/refresh/` | Refresh access token | No |
| POST | `/api/auth/jwt/logout/` | Logout (blacklist token) | Yes |

### Admin Panel

- **URL**: http://localhost:8000/admin/
- Login with superuser credentials

## Example API Usage

### Registration

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Session Login

```bash
curl -X POST http://localhost:8000/api/auth/session/login/ \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### JWT Login

```bash
curl -X POST http://localhost:8000/api/auth/jwt/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### Get Profile (JWT)

```bash
curl -X GET http://localhost:8000/api/auth/me/ \
  -H "Authorization: Bearer <your-access-token>"
```

### Get Profile (Session)

```bash
curl -X GET http://localhost:8000/api/auth/me/ \
  -b cookies.txt
```

## Environment Variables

See `.env.example` for all available environment variables.

Key variables:
- `SECRET_KEY`: Django secret key (change in production)
- `DEBUG`: Debug mode (False in production)
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`: Database credentials
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `CORS_ALLOWED_ORIGINS`: Comma-separated list of allowed CORS origins

## Security Considerations

- Always use HTTPS in production
- Set `DEBUG=False` in production
- Use strong `SECRET_KEY`
- Configure `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` appropriately
- Enable secure cookie settings (automatic when `DEBUG=False`)
- Use environment variables for all sensitive data
- Regularly update dependencies

## Branch Information

This repository has two branches with different authentication implementations:

- **password-auth** (current): Classic email + password with Session + JWT
- **firebase-auth**: Firebase Authentication + FCM notifications

## License

[Your License Here]

## Contributing

[Your Contributing Guidelines Here]
