# Deployment Guide

## 🚀 Production Deployment

### Prerequisites
- Docker and Docker Compose
- PostgreSQL database
- Redis (optional, for session storage)
- Domain name with SSL certificate

### 1. Environment Configuration

Create production environment file:

```bash
# Copy production template
cp .env.production.example .env.production
```

Edit `.env.production`:
```env
# Application
ENVIRONMENT=production
PORT=8000
APP_URL=https://yourdomain.com
CLIENT_URL=https://yourapp.com

# Database
DATABASE_URL=postgresql://user:password@db-host:5432/auth_system_prod

# JWT Secrets (CHANGE THESE IN PRODUCTION)
JWT_SECRET=your-super-secure-production-jwt-secret
JWT_REFRESH_SECRET=your-super-secure-production-refresh-secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=10080
JWT_REFRESH_TOKEN_EXPIRE_MINUTES=43200

# Security
BCRYPT_ROUNDS=12
RATE_LIMIT_WINDOW_SECONDS=900
RATE_LIMIT_MAX_REQUESTS=100

# Logging
LOG_LEVEL=info

# CORS
ALLOWED_ORIGINS=https://yourapp.com,https://admin.yourapp.com
```

### 2. Docker Deployment

#### Build and Run

```bash
# Build Docker image
docker build -t auth-system:latest .

# Run container
docker run -d \
  --name auth-system \
  --env-file .env.production \
  -p 8000:8000 \
  -v /app/logs:/app/logs \
  -v /app/uploads:/app/uploads \
  auth-system:latest
```

#### Using Docker Compose

Create `docker-compose.production.yml`:

```yaml
version: '3.8'

services:
  app:
    image: auth-system:latest
    container_name: auth-system
    env_file:
      - .env.production
    ports:
      - "8000:8000"
    volumes:
      - app_logs:/app/logs
      - app_uploads:/app/uploads
    depends_on:
      - postgres
      - redis
    restart: unless-stopped
    networks:
      - auth-network

  postgres:
    image: postgres:15
    container_name: auth-postgres
    environment:
      POSTGRES_DB: auth_system_prod
      POSTGRES_USER: auth_user
      POSTGRES_PASSWORD: secure-db-password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./docker/postgres/init:/docker-entrypoint-initdb.d
    ports:
      - "5432:5432"
    restart: unless-stopped
    networks:
      - auth-network

  redis:
    image: redis:7-alpine
    container_name: auth-redis
    ports:
      - "6379:6379"
    restart: unless-stopped
    networks:
      - auth-network

  nginx:
    image: nginx:alpine
    container_name: auth-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./docker/nginx/conf.d:/etc/nginx/conf.d
      - ./docker/nginx/ssl:/etc/nginx/ssl
    depends_on:
      - app
    restart: unless-stopped
    networks:
      - auth-network

volumes:
  postgres_data:
  app_logs:
  app_uploads:

networks:
  auth-network:
    driver: bridge
```

Deploy with Docker Compose:

```bash
docker-compose -f docker-compose.production.yml up -d
```

### 3. Database Setup

#### Initial Database Setup

```bash
# Access database container
docker exec -it auth-postgres psql -U auth_user -d auth_system_prod

# Or run setup script
docker exec auth-system python scripts/seed.py
```

#### Database Migrations

If using Alembic for migrations:

```bash
# Run migrations
docker exec auth-system alembic upgrade head

# Create new migration
docker exec auth-system alembic revision --autogenerate -m "description"
```

### 4. Nginx Configuration

Create Nginx configuration at `docker/nginx/conf.d/app.conf`:

```nginx
upstream auth_app {
    server app:8000;
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";

    # API routes
    location /api/ {
        proxy_pass http://auth_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Rate limiting
        limit_req zone=api burst=10 nodelay;
    }

    # Static files
    location /static/ {
        alias /app/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Health check
    location /health {
        proxy_pass http://auth_app;
        access_log off;
    }
}
```

### 5. SSL Certificate

#### Using Let's Encrypt

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renewal setup
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 6. Monitoring and Logging

#### Application Logs

```bash
# View application logs
docker logs -f auth-system

# View specific service logs
docker-compose -f docker-compose.production.yml logs -f app
```

#### Database Monitoring

```bash
# Database performance
docker exec auth-postgres pg_stat_activity

# Connection count
docker exec auth-postgres psql -U auth_user -d auth_system_prod -c "SELECT count(*) FROM pg_stat_activity;"
```

### 7. Backup Strategy

#### Database Backups

Create backup script `scripts/backup.sh`:

```bash
#!/bin/bash
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql"

# Create backup
docker exec auth-postgres pg_dump -U auth_user auth_system_prod > $BACKUP_FILE

# Compress backup
gzip $BACKUP_FILE

# Keep only last 7 backups
ls -t $BACKUP_DIR/db_backup_*.sql.gz | tail -n +8 | xargs rm -f

echo "Backup completed: ${BACKUP_FILE}.gz"
```

Schedule daily backups:

```bash
# Add to crontab
0 2 * * * /app/scripts/backup.sh
```

#### Application Data Backups

```bash
# Backup uploads directory
tar -czf /backups/uploads_$(date +%Y%m%d).tar.gz /app/uploads

# Backup logs
tar -czf /backups/logs_$(date +%Y%m%d).tar.gz /app/logs
```

### 8. Scaling Considerations

#### Horizontal Scaling

For multiple application instances:

1. **Use external Redis** for session storage
2. **Configure database connection pooling**
3. **Use load balancer** with sticky sessions if needed
4. **Externalize file storage** (S3, Cloud Storage)

#### Database Optimization

```sql
-- Add indexes for performance
CREATE INDEX CONCURRENTLY idx_user_roles_user_id ON user_roles(user_id);
CREATE INDEX CONCURRENTLY idx_user_roles_resource_id ON user_roles(resource_id);
CREATE INDEX CONCURRENTLY idx_permissions_code ON permissions(code);

-- Monitor slow queries
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;
```

### 9. Security Hardening

#### Application Security

```bash
# Regular security updates
docker-compose -f docker-compose.production.yml pull
docker-compose -f docker-compose.production.yml up -d

# Vulnerability scanning
docker scan auth-system:latest
```

#### Database Security

```sql
-- Regular user with limited permissions
CREATE USER app_user WITH PASSWORD 'secure-password';
GRANT CONNECT ON DATABASE auth_system_prod TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO app_user;
```

### 10. Health Checks and Monitoring

#### Application Health

```bash
# Health check endpoint
curl -f https://yourdomain.com/health || echo "Application is down"

# Database connectivity
docker exec auth-system python -c "from src.utils.database import engine; engine.connect()"
```

#### Monitoring Setup

Consider integrating with:
- **Prometheus** for metrics
- **Grafana** for dashboards
- **Sentry** for error tracking
- **DataDog** for APM

## 🔄 Zero-Downtime Deployment

```bash
# Blue-green deployment strategy
./scripts/deploy.sh
```

Deployment script should:
1. Build new image
2. Start new containers
3. Wait for health checks
4. Switch traffic
5. Remove old containers

This deployment setup ensures your authentication system runs reliably in production with proper security, monitoring, and backup strategies.
