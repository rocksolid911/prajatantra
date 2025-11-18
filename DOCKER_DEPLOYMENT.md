# Docker Deployment Guide

This guide covers deploying the Prajatantra Django REST Framework backend using Docker and Docker Compose.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Development Deployment](#development-deployment)
- [Production Deployment](#production-deployment)
- [Common Docker Commands](#common-docker-commands)
- [Environment Configuration](#environment-configuration)
- [Database Management](#database-management)
- [Troubleshooting](#troubleshooting)

## Prerequisites

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher

### Installing Docker

#### Ubuntu/Debian
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

#### macOS
Download and install Docker Desktop from https://www.docker.com/products/docker-desktop

#### Windows
Download and install Docker Desktop from https://www.docker.com/products/docker-desktop

Verify installation:
```bash
docker --version
docker-compose --version
```

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd prajatantra
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env as needed (defaults work for development)
   ```

3. **Build and start containers**
   ```bash
   docker-compose up -d --build
   ```

4. **Run migrations**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

6. **Access the application**
   - API: http://localhost:8000
   - Admin: http://localhost:8000/admin
   - API Docs: http://localhost:8000/api/docs

## Development Deployment

### Starting the Application

```bash
# Build images and start containers in detached mode
docker-compose up -d --build

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f web
docker-compose logs -f db
```

### Stopping the Application

```bash
# Stop containers (preserves data)
docker-compose stop

# Stop and remove containers (preserves volumes)
docker-compose down

# Stop and remove containers and volumes (WARNING: deletes data)
docker-compose down -v
```

### Development Workflow

```bash
# Rebuild after code changes
docker-compose up -d --build

# Run migrations after model changes
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate

# Run Django shell
docker-compose exec web python manage.py shell

# Run tests
docker-compose exec web pytest

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

## Production Deployment

### Production docker-compose.yml

Create a `docker-compose.prod.yml` for production:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=${DB_NAME}
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  web:
    build:
      context: .
      dockerfile: Dockerfile
    command: gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4 --timeout 120
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/mediafiles
    expose:
      - 8000
    environment:
      - DEBUG=False
      - SECRET_KEY=${SECRET_KEY}
      - DB_NAME=${DB_NAME}
      - DB_USER=${DB_USER}
      - DB_PASSWORD=${DB_PASSWORD}
      - DB_HOST=db
      - DB_PORT=5432
      - ALLOWED_HOSTS=${ALLOWED_HOSTS}
      - CORS_ALLOWED_ORIGINS=${CORS_ALLOWED_ORIGINS}
      - CSRF_TRUSTED_ORIGINS=${CSRF_TRUSTED_ORIGINS}
    depends_on:
      db:
        condition: service_healthy
    restart: always

  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - static_volume:/app/staticfiles:ro
      - media_volume:/app/mediafiles:ro
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - web
    restart: always

volumes:
  postgres_data:
  static_volume:
  media_volume:
```

### Production Environment Variables

Create a `.env.production` file:

```env
# Django Settings
SECRET_KEY=<your-very-strong-secret-key>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_NAME=prajatantra_prod
DB_USER=prajatantra_user
DB_PASSWORD=<strong-database-password>
DB_HOST=db
DB_PORT=5432

# CORS & CSRF
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
CSRF_TRUSTED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Email Configuration (for password reset)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

### Production Deployment Steps

1. **Set up production environment**
   ```bash
   cp .env.production .env
   # Edit .env with production values
   ```

2. **Generate strong secret key**
   ```bash
   python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
   ```

3. **Build and start production containers**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d --build
   ```

4. **Run migrations**
   ```bash
   docker-compose -f docker-compose.prod.yml exec web python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser
   ```

6. **Collect static files**
   ```bash
   docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
   ```

### Nginx Configuration

Create `nginx.conf` for production:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream django {
        server web:8000;
    }

    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        client_max_body_size 20M;

        location /static/ {
            alias /app/staticfiles/;
        }

        location /media/ {
            alias /app/mediafiles/;
        }

        location / {
            proxy_pass http://django;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

## Common Docker Commands

### Container Management

```bash
# List running containers
docker-compose ps

# View container logs
docker-compose logs -f [service_name]

# Execute command in container
docker-compose exec web <command>

# Restart specific service
docker-compose restart web

# Rebuild specific service
docker-compose up -d --build web
```

### Database Operations

```bash
# Access PostgreSQL shell
docker-compose exec db psql -U postgres -d prajatantra

# Backup database
docker-compose exec db pg_dump -U postgres prajatantra > backup.sql

# Restore database
cat backup.sql | docker-compose exec -T db psql -U postgres -d prajatantra

# Create new database
docker-compose exec db psql -U postgres -c "CREATE DATABASE newdb;"
```

### Django Management Commands

```bash
# Run migrations
docker-compose exec web python manage.py migrate

# Create migrations
docker-compose exec web python manage.py makemigrations

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Django shell
docker-compose exec web python manage.py shell

# Run tests
docker-compose exec web pytest

# Collect static files
docker-compose exec web python manage.py collectstatic
```

## Environment Configuration

### Passing Environment Variables

**Method 1: .env file (Recommended)**
```bash
# Create .env file
cp .env.example .env
# Docker Compose automatically loads .env
docker-compose up -d
```

**Method 2: Command line**
```bash
DB_PASSWORD=secret docker-compose up -d
```

**Method 3: Explicit env file**
```bash
docker-compose --env-file .env.production up -d
```

### Viewing Environment Variables

```bash
# View environment variables in container
docker-compose exec web env

# View specific variable
docker-compose exec web printenv SECRET_KEY
```

## Database Management

### Migrations

```bash
# Create migrations
docker-compose exec web python manage.py makemigrations

# Apply migrations
docker-compose exec web python manage.py migrate

# Show migrations
docker-compose exec web python manage.py showmigrations

# Rollback migration
docker-compose exec web python manage.py migrate accounts 0001
```

### Backup and Restore

```bash
# Backup database
docker-compose exec db pg_dump -U postgres -d prajatantra -F c -f /tmp/backup.dump
docker cp $(docker-compose ps -q db):/tmp/backup.dump ./backup.dump

# Restore database
docker cp ./backup.dump $(docker-compose ps -q db):/tmp/backup.dump
docker-compose exec db pg_restore -U postgres -d prajatantra -c /tmp/backup.dump
```

### Database Shell

```bash
# PostgreSQL shell
docker-compose exec db psql -U postgres -d prajatantra

# Django database shell
docker-compose exec web python manage.py dbshell
```

## Troubleshooting

### Container won't start

```bash
# Check container logs
docker-compose logs web

# Check all logs
docker-compose logs

# Rebuild from scratch
docker-compose down -v
docker-compose up -d --build
```

### Database connection errors

```bash
# Verify database is running
docker-compose ps db

# Check database logs
docker-compose logs db

# Test database connection
docker-compose exec web python manage.py check --database default

# Restart database
docker-compose restart db
```

### Permission errors

```bash
# Fix permission issues (Linux)
sudo chown -R $USER:$USER .

# Run as specific user
docker-compose exec -u root web <command>
```

### Clean slate restart

```bash
# Remove everything (WARNING: deletes all data)
docker-compose down -v
docker system prune -a
docker volume prune

# Start fresh
docker-compose up -d --build
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### Check container resource usage

```bash
# View container stats
docker stats

# View docker compose resource usage
docker-compose top
```

## Security Best Practices

1. **Never commit .env files** - Use .env.example as template
2. **Use strong SECRET_KEY** - Generate unique key for production
3. **Set DEBUG=False** in production
4. **Use HTTPS** - Configure SSL certificates with Let's Encrypt
5. **Restrict ALLOWED_HOSTS** - Only allow your domain
6. **Use strong database passwords**
7. **Regularly update images**:
   ```bash
   docker-compose pull
   docker-compose up -d --build
   ```
8. **Limit exposed ports** - Only expose necessary ports
9. **Use Docker secrets** for sensitive data in production
10. **Regular backups** - Automate database backups

## Monitoring and Logs

### View Logs

```bash
# All logs
docker-compose logs -f

# Specific service
docker-compose logs -f web

# Last 100 lines
docker-compose logs --tail=100 web

# Since specific time
docker-compose logs --since 2023-01-01T00:00:00 web
```

### Monitor Resources

```bash
# Container stats
docker stats

# Specific container
docker stats prajatantra_web_1
```

## Updating the Application

```bash
# Pull latest code
git pull origin password-auth

# Rebuild and restart
docker-compose up -d --build

# Run new migrations
docker-compose exec web python manage.py migrate

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

## Branch-Specific Notes

### password-auth branch
- Uses standard Django authentication
- No Firebase dependencies
- Email-based password reset

### firebase-auth branch
- Requires Firebase credentials in environment
- Additional Firebase Admin SDK dependencies
- FCM for push notifications

See branch-specific README for detailed differences.
