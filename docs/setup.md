# Setup Guide

## 🛠️ Local Development Setup

### Prerequisites
- Python 3.10 or higher
- PostgreSQL 12 or higher
- Redis (optional, for session storage)

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd auth-system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

### 3. Database Configuration

```bash
# Create PostgreSQL database
createdb auth_system
createdb auth_system_test

# Setup environment variables
cp .env.example .env
```

Edit `.env` file:
```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/auth_system
DATABASE_TEST_URL=postgresql://user:password@localhost:5432/auth_system_test

# JWT Configuration
JWT_SECRET=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=10080
JWT_REFRESH_SECRET=your-refresh-token-secret
JWT_REFRESH_TOKEN_EXPIRE_MINUTES=43200

# Application Settings
ENVIRONMENT=development
PORT=8000
APP_URL=http://localhost:8000
CLIENT_URL=http://localhost:3000

# Security
BCRYPT_ROUNDS=12
RATE_LIMIT_WINDOW_SECONDS=900
RATE_LIMIT_MAX_REQUESTS=100

# Logging
LOG_LEVEL=info
```

### 4. Database Initialization

```bash
# Run database migrations (if using Alembic)
alembic upgrade head

# Or create tables directly
python -c "from src.utils.database import init_db; import asyncio; asyncio.run(init_db())"

# Seed initial data
python scripts/seed.py
```

The seed script creates:
- Admin user: `admin@example.com` / `admin123`
- Regular user: `user@example.com` / `user123`
- Basic roles and permissions
- Sample stores and products

### 5. Start Development Server

```bash
# Start FastAPI development server
uvicorn src.main:app --reload --port 8000

# Or use the script
./scripts/start_dev.sh
```

### 6. Verify Installation

Open your browser and navigate to:
- **API Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🧪 Testing Setup

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html --cov-report=term-missing

# Run specific test categories
pytest tests/unit/ -v           # Unit tests
pytest tests/integration/ -v    # Integration tests
pytest tests/ -k "auth"         # Tests with "auth" in name

# Run with test script
./scripts/test.sh
```

### Test Database

The test suite automatically uses a separate database defined in `DATABASE_TEST_URL`. Test data is isolated and cleaned up after each test.

### Code Quality Checks

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Linting
flake8 src/ tests/

# Type checking
mypy src/

# Run all checks
./scripts/check.sh
```

## 🔧 Development Tools

### Database Management

```bash
# Database shell
psql $DATABASE_URL

# Reset database
python scripts/reset_db.py

# Create migration (if using Alembic)
alembic revision --autogenerate -m "description"
```

### Debugging

```bash
# Enable debug logging
export LOG_LEVEL=debug

# Start with debugger
uvicorn src.main:app --reload --port 8000 --log-level debug
```

### API Testing

```bash
# Using curl for API testing
curl -X GET http://localhost:8000/health
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'
```

## 🐳 Docker Development

### Using Docker Compose

```bash
# Start all services
docker-compose -f docker/docker-compose.dev.yml up -d

# View logs
docker-compose -f docker/docker-compose.dev.yml logs -f

# Stop services
docker-compose -f docker/docker-compose.dev.yml down
```

### Database Connections

- **Application Database**: `localhost:5432`
- **Test Database**: `localhost:5433` (if running in parallel)
- **Redis**: `localhost:6379` (if enabled)

## 🔐 Initial User Accounts

After running the seed script, you'll have these test accounts:

### Admin Account
- **Email**: `admin@example.com`
- **Password**: `admin123`
- **Permissions**: Full system access

### Regular User Account
- **Email**: `user@example.com`
- **Password**: `user123`
- **Permissions**: Basic user permissions

### Store Manager Account
- **Email**: `manager@example.com`
- **Password**: `manager123`
- **Permissions**: Manage specific stores

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify DATABASE_URL in .env
   - Ensure database exists

2. **Import Errors**
   - Verify virtual environment is activated
   - Check Python path includes src directory
   - Run `pip install -e .` for development install

3. **Permission Errors**
   - Run seed script to create initial permissions
   - Check user has appropriate roles assigned
   - Verify resource context in permission checks

4. **JWT Errors**
   - Check JWT_SECRET is set in .env
   - Verify token expiration settings
   - Ensure consistent algorithm usage

### Getting Help

- Check application logs for detailed error messages
- Review API documentation at `/docs`
- Examine test cases for usage examples
- Check database state with direct queries
