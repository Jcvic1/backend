# Database Schema Documentation

## 🗄️ Database Overview

The system uses PostgreSQL with a carefully designed schema supporting advanced RBAC with resource-level permissions.

## 📊 Core Tables

### 1. Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    middle_name VARCHAR(50),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    last_login TIMESTAMP,
    sessions TEXT[], -- Array of active session tokens
    max_session INTEGER DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

**Purpose**: User authentication and basic profile information.

**Key Features**:

- Email-based authentication
- Session management with concurrent session limits
- Soft deletion via `is_active` flag
- Audit timestamps

### 2. Roles Table

```sql
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

**Purpose**: Define role types (Admin, Manager, User, etc.).

**Example Data**:

```sql
INSERT INTO roles (name, description) VALUES
('admin', 'System administrator with full access'),
('store_manager', 'Can manage specific stores'),
('inventory_manager', 'Can manage product inventory'),
('customer', 'Regular customer with basic access');
```

### 3. Permissions Table

```sql
CREATE TABLE permissions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

**Purpose**: Define individual actions that can be performed.

**Permission Code Convention**: `resource.action`

**Example Data**:

```sql
INSERT INTO permissions (name, code, description) VALUES
('Read Users', 'user.read', 'Can view user accounts'),
('Manage Users', 'user.manage', 'Can create/edit/delete users'),
('Create Products', 'product.create', 'Can create new products'),
('Edit Products', 'product.update', 'Can edit existing products'),
('Read Orders', 'order.read', 'Can view orders'),
('Process Orders', 'order.process', 'Can process and fulfill orders'),
('Manage Store', 'store.manage', 'Can manage store settings');
```

### 4. Resources Table

```sql
CREATE TABLE resources (
    id SERIAL PRIMARY KEY,
    type VARCHAR(50) NOT NULL,           -- 'store', 'project', 'team'
    identifier VARCHAR(100) NOT NULL,    -- 'store_downtown', 'project_123'
    name VARCHAR(100) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ,
    UNIQUE(type, identifier)
);
```

**Purpose**: Represent entities that can be protected with permissions.

**Example Data**:

```sql
INSERT INTO resources (type, identifier, name, description) VALUES
('store', 'store_downtown', 'Downtown Store', 'Main downtown location'),
('store', 'store_mall', 'Mall Branch', 'Shopping mall location'),
('project', 'project_website', 'Website Redesign', 'Company website redesign project');
```

## 🔗 Relationship Tables

### 5. UserRoles Table

```sql
CREATE TABLE user_roles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES roles(id) ON DELETE CASCADE,
    resource_id INTEGER REFERENCES resources(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Purpose**: Assign roles to users with optional resource context.

**Key Scenarios**:

**Global Admin** (access to everything):

```sql
INSERT INTO user_roles (user_id, role_id, resource_id) VALUES
(1, 1, NULL);  -- Admin role with no resource context
```

**Store Manager** (access to specific store only):

```sql
INSERT INTO user_roles (user_id, role_id, resource_id) VALUES
(2, 2, 1);  -- Store manager role for resource_id 1 (store_downtown)
```

**Project Member** (access to specific project):

```sql
INSERT INTO user_roles (user_id, role_id, resource_id) VALUES
(3, 3, 3);  -- Project member role for resource_id 3 (project_website)
```

### 6. RolePermissions Table

```sql
CREATE TABLE role_permissions (
    id SERIAL PRIMARY KEY,
    role_id INTEGER REFERENCES roles(id) ON DELETE CASCADE,
    permission_id INTEGER REFERENCES permissions(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Purpose**: Link permissions to roles.

**Example**:

```sql
-- Admin role gets all permissions
INSERT INTO role_permissions (role_id, permission_id)
SELECT 1, id FROM permissions;

-- Store manager role gets store-related permissions
INSERT INTO role_permissions (role_id, permission_id) VALUES
(2, 3),  -- product.create
(2, 4),  -- product.update
(2, 5),  -- order.read
(2, 6),  -- order.process
(2, 7);  -- store.manage
```

## 🏪 Store Domain Tables

### 7. Stores Table

```sql
CREATE TABLE stores (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,    -- 'downtown', 'mall'
    name VARCHAR(100) NOT NULL,
    description TEXT,
    address TEXT,
    phone VARCHAR(20),
    email VARCHAR(255),
    website VARCHAR(255),
    currency VARCHAR(10) DEFAULT 'USD',
    timezone VARCHAR(50) DEFAULT 'UTC',
    is_online BOOLEAN DEFAULT true,
    max_products INTEGER DEFAULT 1000,
    resource_id INTEGER REFERENCES resources(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

**Purpose**: Store business information with resource linkage.

### 8. Products Table

```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    sku VARCHAR(100) UNIQUE NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    compare_at_price DECIMAL(10,2),
    cost_price DECIMAL(10,2),
    is_active BOOLEAN DEFAULT true,
    is_digital BOOLEAN DEFAULT false,
    weight DECIMAL(8,2),
    dimensions VARCHAR(100),
    store_id INTEGER REFERENCES stores(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

### 9. Categories Table

```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    slug VARCHAR(100) NOT NULL,
    image_url VARCHAR(500),
    is_active BOOLEAN DEFAULT true,
    sort_order INTEGER DEFAULT 0,
    store_id INTEGER REFERENCES stores(id) ON DELETE CASCADE,
    parent_id INTEGER REFERENCES categories(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

### 10. Inventory Table

```sql
CREATE TABLE inventory (
    id SERIAL PRIMARY KEY,
    quantity INTEGER DEFAULT 0 NOT NULL,
    low_stock_threshold INTEGER DEFAULT 5,
    reorder_quantity INTEGER DEFAULT 25,
    product_id INTEGER UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    store_id INTEGER REFERENCES stores(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
```

### 11. Orders Table

```sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    total_amount DECIMAL(10,2) NOT NULL,
    tax_amount DECIMAL(10,2) DEFAULT 0,
    shipping_amount DECIMAL(10,2) DEFAULT 0,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    final_amount DECIMAL(10,2) NOT NULL,
    customer_email VARCHAR(255) NOT NULL,
    customer_phone VARCHAR(20),
    shipping_address TEXT,
    billing_address TEXT,
    payment_method VARCHAR(50),
    payment_status VARCHAR(20) DEFAULT 'pending',
    transaction_id VARCHAR(100),
    store_id INTEGER REFERENCES stores(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ,
    paid_at TIMESTAMPTZ,
    shipped_at TIMESTAMPTZ
);
```

### 12. OrderItems Table

```sql
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER REFERENCES products(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 🔍 Key Database Relationships

### Permission Inheritance Hierarchy

```
Users ← UserRoles → Roles → RolePermissions → Permissions
                    ↓
               Resources ← Stores
                    ↓
          Products/Orders/Categories
```

### Resource Context Flow

```
User → [UserRole with Resource] → Permissions
                               ↓
                     Specific Store/Project
                               ↓
                   Store-specific Content
```

## 🎯 Important Indexes

```sql
-- Performance optimization indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_is_active ON users(is_active);

CREATE INDEX idx_user_roles_user_id ON user_roles(user_id);
CREATE INDEX idx_user_roles_resource_id ON user_roles(resource_id);
CREATE INDEX idx_user_roles_composite ON user_roles(user_id, resource_id);

CREATE INDEX idx_role_permissions_role_id ON role_permissions(role_id);
CREATE INDEX idx_permissions_code ON permissions(code);

CREATE INDEX idx_resources_type_identifier ON resources(type, identifier);
CREATE INDEX idx_resources_type ON resources(type);

CREATE INDEX idx_stores_code ON stores(code);
CREATE INDEX idx_stores_resource_id ON stores(resource_id);
CREATE INDEX idx_products_store_id ON products(store_id);
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_orders_store_id ON orders(store_id);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
```

## 💾 Sample Queries

### Check User Permissions for Specific Resource

```sql
SELECT p.code
FROM permissions p
JOIN role_permissions rp ON p.id = rp.permission_id
JOIN user_roles ur ON rp.role_id = ur.role_id
JOIN resources r ON ur.resource_id = r.id
WHERE ur.user_id = 1
AND r.type = 'store'
AND r.identifier = 'store_downtown';
```

### Get All Stores User Can Access

```sql
SELECT s.*
FROM stores s
JOIN resources r ON s.resource_id = r.id
JOIN user_roles ur ON r.id = ur.resource_id
WHERE ur.user_id = 1
AND ur.role_id IN (
    SELECT role_id FROM role_permissions
    WHERE permission_id IN (SELECT id FROM permissions WHERE code = 'store.read')
);
```

### Find Users with Access to Specific Store

```sql
SELECT u.*, r.name as role_name
FROM users u
JOIN user_roles ur ON u.id = ur.user_id
JOIN roles r ON ur.role_id = r.id
JOIN resources res ON ur.resource_id = res.id
WHERE res.type = 'store'
AND res.identifier = 'store_downtown'
AND u.is_active = true;
```

## 🔄 Database Maintenance

### Regular Maintenance Tasks

```sql
-- Clean up inactive users (soft delete)
UPDATE users SET is_active = false WHERE last_login < NOW() - INTERVAL '1 year';

-- Archive old orders
UPDATE orders SET status = 'archived'
WHERE status = 'delivered'
AND created_at < NOW() - INTERVAL '2 years';

-- Update inventory low stock alerts
UPDATE inventory
SET low_stock_threshold = 10
WHERE quantity <= low_stock_threshold;
```

### Performance Monitoring

```sql
-- Check table sizes
SELECT
    table_name,
    pg_size_pretty(pg_total_relation_size(quote_ident(table_name))) as size
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY pg_total_relation_size(quote_ident(table_name)) DESC;

-- Monitor index usage
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;
```

This database schema provides a robust foundation for the permission system while maintaining performance and scalability for enterprise-level applications.
