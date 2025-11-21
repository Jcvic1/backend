# Permission System Documentation

## 🏗️ System Architecture Overview

Our permission system implements a sophisticated **Role-Based Access Control (RBAC)** with **resource-level context** and **permission inheritance**. This provides fine-grained access control while maintaining flexibility and performance.

## 🔑 Core Concepts

### 1. Users

**Definition**: Individuals who authenticate to the system.

**Properties**:

- Have authentication credentials (email/password)
- Can be assigned multiple roles
- Can have different roles in different contexts
- Support session management and concurrent logins

### 2. Roles

**Definition**: Named sets of permissions that define what actions can be performed.

**Examples**:

- `admin` - Full system access
- `store_manager` - Can manage specific stores
- `inventory_manager` - Can manage product inventory
- `customer` - Basic user permissions

### 3. Permissions

**Definition**: Individual actions that can be performed in the system.

**Naming Convention**: `resource.action`

**Examples**:

- `user.read` - View user accounts
- `user.manage` - Create/edit/delete users
- `product.create` - Create new products
- `order.process` - Process and fulfill orders
- `store.manage` - Manage store settings

### 4. Resources

**Definition**: Entities that can be protected with permissions.

**Properties**:

- Have a type (store, project, team)
- Have a unique identifier
- Can be linked to business entities (stores, projects)
- Provide context for permission checks

**Examples**:

- `type: "store", identifier: "store_downtown"`
- `type: "project", identifier: "project_website"`
- `type: "team", identifier: "team_development"`

### 5. UserRoles

**Definition**: Assignment of roles to users with optional resource context.

**Key Feature**: Enables the same user to have different roles in different contexts.

## 🎯 Permission Context Levels

### Level 1: Global Permissions

**Definition**: System-wide access without resource context.

**Use Cases**:

- User management
- System configuration
- Global reporting
- Role and permission administration

**Example**:

```python
# User has global admin role
UserRole(user_id=1, role_id=1, resource_id=None)

# Can perform any action anywhere
await checker.check_permission(1, "user.manage", None, None)  # ✅ True
await checker.check_permission(1, "product.update", "store", "store_downtown")  # ✅ True
```

### Level 2: Resource-Specific Permissions

**Definition**: Access limited to specific resources.

**Use Cases**:

- Store management
- Project access
- Team-specific operations

**Example**:

```python
# User is manager for Downtown store only
UserRole(user_id=2, role_id=2, resource_id=123)  # Resource: store_downtown

# Can only access Downtown store
await checker.check_permission(2, "product.update", "store", "store_downtown")  # ✅ True
await checker.check_permission(2, "product.update", "store", "store_mall")      # ❌ False
await checker.check_permission(2, "user.manage", None, None)                  # ❌ False
```

### Level 3: Content Permissions (Inherited)

**Definition**: Permissions inherited from parent resources.

**Use Cases**:

- Product management within stores
- Task management within projects
- File access within teams

**Example**:

```python
# Product belongs to Store
product = Product(store_id=1)  # Store: Downtown
store = Store(id=1, resource_id=123)  # Resource: store_downtown

# Permission is checked on the store, not the product
await checker.check_permission(2, "product.update", "store", "store_downtown")  # ✅ True
```

## 🔄 Permission Checking Flow

### Step-by-Step Process

1. **Authentication**

   ```python
   # Verify JWT token and get user
   user = await get_current_user(credentials, db)
   ```

2. **Context Identification**

   ```python
   # Determine which resource is being accessed
   resource_type = "store"
   resource_identifier = "store_downtown"
   ```

3. **Permission Verification**

   ```python
   # Check if user has required permission in context
   has_access = await checker.check_permission(
       user.id,
       "product.update",
       resource_type,
       resource_identifier
   )
   ```

4. **Access Decision**
   ```python
   if not has_access:
       raise HTTPException(403, "Insufficient permissions")
   ```

### Algorithm Details

```python
def check_permission(user_id, permission_code, resource_type, resource_identifier):
    # 1. Get all user roles with resource context
    user_roles = get_user_roles(user_id)

    for user_role in user_roles:
        # 2. Check if role has the required permission
        if role_has_permission(user_role.role_id, permission_code):

            # 3. Check resource context match
            if check_resource_context(user_role, resource_type, resource_identifier):
                return True

    return False
```

## 🛠️ Implementation Examples

### Route Protection

```python
# Global permission (admin panel)
@require_global_permission("user.manage")
@router.get("/admin/users")
async def get_all_users():
    # Only users with global user.manage permission can access
    pass

# Store-specific permission
@require_store_permission("product.create")
@router.post("/stores/{store_code}/products")
async def create_store_product(store_code: str):
    # Only users with product.create permission for this store can access
    pass

# Custom resource permission
@require_permission("project.manage", "project", "project_id")
@router.put("/projects/{project_id}")
async def update_project(project_id: str):
    # Only users with project.manage permission for this project can access
    pass
```

### Service Layer Permission Checks

```python
class ProductService:
    async def update_product(self, user_id: int, product_id: int, update_data: dict):
        # 1. Get product and its store
        product = await self.product_repo.get_by_id(product_id)
        store = await self.store_repo.get_by_id(product.store_id)

        # 2. Check permission on parent resource (store)
        checker = PermissionChecker(self.db)
        has_access = await checker.check_permission(
            user_id=user_id,
            permission_code="product.update",
            resource_type="store",
            resource_identifier=store.resource.identifier
        )

        if not has_access:
            raise ValueError("No permission to edit products in this store")

        # 3. Perform the update
        return await self.product_repo.update(product_id, update_data)
```

### Complex Permission Scenarios

```python
# Multi-role user accessing different resources
user_roles = [
    UserRole(user_id=1, role_id=2, resource_id=123),  # Store manager: Downtown
    UserRole(user_id=1, role_id=3, resource_id=456),  # Project member: Website
]

# User can manage Downtown store AND participate in Website project
await checker.check_permission(1, "product.update", "store", "store_downtown")  # ✅ True
await checker.check_permission(1, "task.create", "project", "project_website")  # ✅ True
await checker.check_permission(1, "product.update", "store", "store_mall")      # ❌ False
```

## 📊 Permission Matrix

### Standard Permission Set

```python
PERMISSION_MATRIX = {
    # User Management
    "user.read": "View user accounts",
    "user.create": "Create new users",
    "user.update": "Edit existing users",
    "user.delete": "Delete users",
    "user.manage": "Full user management",

    # Role Management
    "role.read": "View roles",
    "role.create": "Create new roles",
    "role.update": "Edit existing roles",
    "role.delete": "Delete roles",
    "role.manage": "Full role management",

    # Permission Management
    "permission.read": "View permissions",
    "permission.create": "Create new permissions",
    "permission.update": "Edit existing permissions",
    "permission.delete": "Delete permissions",
    "permission.manage": "Full permission management",

    # Store Management
    "store.read": "View store details",
    "store.create": "Create new stores",
    "store.update": "Edit store information",
    "store.delete": "Delete stores",
    "store.manage": "Full store management",

    # Product Management
    "product.read": "View products",
    "product.create": "Create new products",
    "product.update": "Edit existing products",
    "product.delete": "Delete products",
    "product.manage": "Full product management",

    # Order Management
    "order.read": "View orders",
    "order.create": "Create new orders",
    "order.process": "Process and fulfill orders",
    "order.cancel": "Cancel orders",
    "order.manage": "Full order management",

    # Inventory Management
    "inventory.read": "View inventory",
    "inventory.update": "Update inventory levels",
    "inventory.manage": "Full inventory management",

    # Analytics
    "analytics.read": "View analytics and reports",
    "analytics.export": "Export analytics data",

    # System
    "system.settings": "Manage system settings",
    "system.backup": "Perform system backups",
    "system.admin": "Full system administration",
}
```

### Role Definitions

```python
ROLE_DEFINITIONS = {
    "admin": {
        "description": "System administrator with full access",
        "permissions": ["*"],  # All permissions
        "global": True
    },

    "store_manager": {
        "description": "Can manage specific stores",
        "permissions": [
            "store.manage",
            "product.read", "product.create", "product.update",
            "order.read", "order.process", "order.cancel",
            "inventory.read", "inventory.update",
            "analytics.read"
        ],
        "global": False
    },

    "inventory_manager": {
        "description": "Can manage product inventory",
        "permissions": [
            "product.read",
            "inventory.read", "inventory.update", "inventory.manage"
        ],
        "global": False
    },

    "customer": {
        "description": "Regular customer with basic access",
        "permissions": [
            "product.read",
            "order.create", "order.read"
        ],
        "global": False
    }
}
```

## 🔒 Security Best Practices

### 1. Principle of Least Privilege

- Assign only necessary permissions
- Use resource context to limit access scope
- Regularly review and audit permissions

### 2. Regular Auditing

```python
# Audit user permissions
async def audit_user_permissions(user_id: int):
    checker = PermissionChecker(db)

    # Get all permissions user has
    all_permissions = await checker.get_user_permissions(user_id)

    # Get accessible resources
    accessible_stores = await checker.get_accessible_resources(
        user_id, "store", "store.read"
    )

    return {
        "user_id": user_id,
        "permissions": all_permissions,
        "accessible_stores": accessible_stores
    }
```

### 3. Permission Validation

```python
# Validate permission assignments
async def validate_role_assignment(user_id: int, role_id: int, resource_id: int):
    # Check if user already has this role for this resource
    existing = await user_role_repo.get_by_user_and_resource(user_id, resource_id)
    if existing:
        raise ValueError("User already has a role for this resource")

    # Check if assignment makes sense
    role = await role_repo.get_by_id(role_id)
    resource = await resource_repo.get_by_id(resource_id)

    if role.global_only and resource_id is not None:
        raise ValueError("Global roles cannot be assigned to specific resources")
```

## 🚀 Advanced Features

### 1. Permission Inheritance

Content models inherit permissions from their parent resources:

- Products inherit from Stores
- Tasks inherit from Projects
- Files inherit from Teams

### 2. Multi-Tenant Support

The resource system naturally supports multi-tenant applications:

```python
# Different tenants have different resource sets
tenant_a_stores = await checker.get_accessible_resources(user_id, "store")
tenant_b_stores = await checker.get_accessible_resources(user_id, "store")
# Results are automatically filtered by user's resource access
```

### 3. Dynamic Permission Checking

```python
# Check multiple permissions
async def check_multiple_permissions(
    user_id: int,
    requirements: List[PermissionRequirement]
) -> bool:
    for req in requirements:
        has_perm = await checker.check_permission(
            user_id, req.permission_code, req.resource_type, req.resource_identifier
        )
        if not has_perm:
            return False
    return True
```

## 📈 Performance Considerations

### Database Optimization

- Use appropriate indexes on permission tables
- Cache frequently checked permissions
- Use JOINs efficiently in permission queries

### Caching Strategy

```python
# Cache user permissions for short periods
@cache(ttl=300)  # 5 minutes
async def get_user_permissions_cached(user_id: int, resource_context: str) -> List[str]:
    return await checker.get_user_permissions(user_id, resource_context)
```

This permission system provides enterprise-grade access control that is both powerful and flexible, capable of handling complex multi-tenant, multi-role scenarios while maintaining performance and security.
