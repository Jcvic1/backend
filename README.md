# Custom Authentication & Authorization System

Production-ready FastAPI backend with advanced Role-Based Access Control (RBAC) and resource-level permissions.

## 🚀 Features

### Core Authentication

- **JWT-based Authentication** with access & refresh tokens
- **Session Management** with configurable concurrent sessions
- **Secure Password Hashing** using bcrypt
- **Email-based User Registration** and login

### Advanced Authorization System

- **Custom RBAC (Role-Based Access Control)** with fine-grained permissions
- **Resource-Level Permissions** with context-aware access control
- **Multi-Tenant Support** through resource isolation
- **Hierarchical Permission Inheritance** from resources to content
- **Flexible Role Assignment** with global and scoped contexts

### Business Domains

- **Store Management** - Multi-store e-commerce support
- **Product & Inventory Management** - Complete catalog system
- **Order Processing** - End-to-end order lifecycle
- **User Management** - Comprehensive user administration

### Development Excellence

- **Test Coverage** with unit and integration tests
- **Type Hints & Documentation** throughout codebase
- **API Documentation** with Swagger UI and ReDoc
- **Code Quality** with Black, isort, flake8, and mypy

## 🏗️ System Architecture

### Permission System Overview

Our system implements a sophisticated permission model with three levels of access control:

1. **Global Permissions** - System-wide access (e.g., user management)
2. **Resource Permissions** - Access to specific resources (e.g., store management)
3. **Content Permissions** - Access to content within resources (e.g., product editing)

### Database Schema

```
Users → UserRoles → Roles → RolePermissions → Permissions
                    ↓
               Resources ← Stores/Projects/Teams
                    ↓
               Products/Orders/Tasks (Content)
```

## 🛠️ Quick Start

Choose your setup method:

## **Option 1: Docker Setup (Recommended)**
_Fastest way to get started with automatic environment setup._

```bash
# Make the deployment script executable and run
chmod +x ./scripts/deploy.sh

./scripts/deploy.sh

```

## **Option 2: Manual Setup**
_For development and custom configurations._

```bash

# 1. Setup environment
python -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env 
# Edit .env file and add your PostgreSQL database URL

# 4. Initialize database
python3 -m scripts.seed

# 5. Start development server
uvicorn src.main:app --reload --port 8000
```

## 📚 API Documentation

Once running, access the API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔐 Permission System Deep Dive

### Core Concepts

- **Users** - System users with authentication credentials
- **Roles** - Named sets of permissions (Admin, Manager, User)
- **Permissions** - Actions that can be performed (user.manage, product.update)
- **Resources** - Entities that can be protected (stores, projects, teams)
- **UserRoles** - Assignment of roles to users with optional resource context

### Permission Checking Flow

1. **Authentication** - Verify JWT token and get user
2. **Context Identification** - Determine which resource is being accessed
3. **Permission Verification** - Check if user has required permission in context
4. **Access Decision** - Grant or deny access based on permissions

### Resource Context Examples

```python
# Global Admin - Access to everything
UserRole(user_id=1, role_id=1, resource_id=None)

# Store Manager - Access to specific store only
UserRole(user_id=2, role_id=2, resource_id=123)  # Resource: store_downtown

# Project Member - Access to specific project
UserRole(user_id=3, role_id=3, resource_id=456)  # Resource: project_website
```

## 🏪 Store Domain Example

The system includes a complete e-commerce domain demonstrating:

- **Multi-store management** with isolated permissions
- **Product catalog** with categories and inventory
- **Order processing** with status tracking
- **Inventory management** with stock tracking

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test categories
pytest tests/unit/ -v
pytest tests/integration/ -v

# Run with test script
./scripts/test.sh
```

## 📦 Deployment

See `docs/deployment.md` for production deployment instructions using Docker and cloud platforms.

## 🔧 Configuration

Key environment variables:

- `DATABASE_URL` - PostgreSQL connection string
- `JWT_SECRET` - Secret for JWT token signing
- `JWT_ALGORITHM` - JWT signing algorithm (default: HS256)
- `RATE_LIMIT_MAX_REQUESTS` - API rate limiting
- `LOG_LEVEL` - Application logging level

## 🤝 Contributing

1. Follow code style with Black and isort
2. Write tests for new features
3. Update documentation
4. Ensure all tests pass
5. Submit pull request

## 📄 License

This project is licensed under the MIT License.
