import asyncio
import bcrypt
import random
from typing import Dict, List

from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories import ResourceRepository
from src.config.database import async_session, Base, engine
from src.models import (
    Resource,
    User,
    Role,
    Permission,
    UserRole,
    RolePermission,
    Store,
    Product,
    Category,
    Inventory,
    Order,
    OrderItem,
)


class SeedData:
    """Database seeder for e-commerce application."""

    def __init__(self) -> None:
        """Initialize seeder with database engine."""
        self.engine = engine
        self.SessionLocal = async_session

    async def init_db(self) -> None:
        """Initialize database tables.

        Returns:
            None
        """
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def drop_tables(self) -> None:
        """Drop all database tables.

        Returns:
            None
        """
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    def _hash_password(self, password: str) -> str:
        """Generate password hash.

        Args:
            password: Plain text password

        Returns:
            str: Hashed password
        """
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed_password.decode("utf-8")

    async def seed_permissions(self, db: AsyncSession) -> List[Permission]:
        """Seed permissions data.

        Args:
            db: Database session

        Returns:
            List[Permission]: Created permissions
        """
        permissions_data = [
            # User Management
            {
                "name": "Read Users",
                "code": "user.read",
                "description": "View user profiles",
            },
            {
                "name": "Create Users",
                "code": "user.create",
                "description": "Create new users",
            },
            {
                "name": "Update Users",
                "code": "user.update",
                "description": "Update user information",
            },
            {
                "name": "Delete Users",
                "code": "user.delete",
                "description": "Delete users",
            },
            {
                "name": "Activate Users",
                "code": "user.activate",
                "description": "Activate users",
            },
            {
                "name": "Deactivate Users",
                "code": "user.deactivate",
                "description": "Deactivate users",
            },
            {
                "name": "Impersonate Users",
                "code": "user.impersonate",
                "description": "Impersonate other users",
            },
            # Role Management
            {"name": "Read Roles", "code": "role.read", "description": "View roles"},
            {
                "name": "Create Roles",
                "code": "role.create",
                "description": "Create new roles",
            },
            {
                "name": "Update Roles",
                "code": "role.update",
                "description": "Update role information",
            },
            {
                "name": "Delete Roles",
                "code": "role.delete",
                "description": "Delete roles",
            },
            # Permission Management
            {
                "name": "Read Permissions",
                "code": "permission.read",
                "description": "View permissions",
            },
            {
                "name": "Create Permissions",
                "code": "permission.create",
                "description": "Create new permissions",
            },
            {
                "name": "Update Permissions",
                "code": "permission.update",
                "description": "Update permission information",
            },
            {
                "name": "Delete Permissions",
                "code": "permission.delete",
                "description": "Delete permissions",
            },
            {
                "name": "Assign Permissions",
                "code": "permission.assign",
                "description": "Assign permissions to roles",
            },
            {
                "name": "Revoke Permissions",
                "code": "permission.revoke",
                "description": "Remove permissions from roles",
            },
            # Store Management
            {
                "name": "Read Stores",
                "code": "store.read",
                "description": "View store information",
            },
            {
                "name": "Create Stores",
                "code": "store.create",
                "description": "Create new stores",
            },
            {
                "name": "Update Stores",
                "code": "store.update",
                "description": "Update store details",
            },
            {
                "name": "Delete Stores",
                "code": "store.delete",
                "description": "Delete stores",
            },
            # Product Management
            {
                "name": "Read Products",
                "code": "product.read",
                "description": "View products",
            },
            {
                "name": "Create Products",
                "code": "product.create",
                "description": "Create new products",
            },
            {
                "name": "Update Products",
                "code": "product.update",
                "description": "Update product information",
            },
            {
                "name": "Delete Products",
                "code": "product.delete",
                "description": "Delete products",
            },
            # Category Management
            {
                "name": "Read Categories",
                "code": "category.read",
                "description": "View categories",
            },
            {
                "name": "Create Categories",
                "code": "category.create",
                "description": "Create new categories",
            },
            {
                "name": "Update Categories",
                "code": "category.update",
                "description": "Update category information",
            },
            {
                "name": "Delete Categories",
                "code": "category.delete",
                "description": "Delete categories",
            },
            # Inventory Management
            {
                "name": "Read Inventory",
                "code": "inventory.read",
                "description": "View inventory",
            },
            {
                "name": "Update Inventory",
                "code": "inventory.update",
                "description": "Update inventory levels",
            },
            # Order Management
            {"name": "Read Orders", "code": "order.read", "description": "View orders"},
            {
                "name": "Create Orders",
                "code": "order.create",
                "description": "Create new orders",
            },
            {
                "name": "Update Orders",
                "code": "order.update",
                "description": "Update order information",
            },
            # Analytics
            {
                "name": "Read Analytics",
                "code": "analytics.read",
                "description": "View analytics dashboards",
            },
        ]

        permissions = []
        for perm_data in permissions_data:
            permission = Permission(**perm_data)
            db.add(permission)
            permissions.append(permission)

        await db.commit()
        print(f"✅ Created {len(permissions)} permissions")
        return permissions

    async def seed_roles(self, db: AsyncSession) -> Dict[str, Role]:
        """Seed roles data.

        Args:
            db: Database session

        Returns:
            Dict[str, Role]: Dictionary of created roles
        """
        roles_data = [
            {
                "name": "super_admin",
                "description": "Full system administrator with all permissions",
            },
            {
                "name": "admin",
                "description": "System administrator with most permissions",
            },
            {"name": "support", "description": "Customer support role"},
            {"name": "store_owner", "description": "Full access to owned stores"},
            {"name": "store_manager", "description": "Manage store operations"},
            {"name": "store_staff", "description": "Basic store operations"},
            {"name": "store_viewer", "description": "Read-only store access"},
            {
                "name": "premium_customer",
                "description": "Premium customer with enhanced features",
            },
            {"name": "customer", "description": "Standard customer role"},
        ]

        roles = {}
        for role_data in roles_data:
            role = Role(**role_data)
            db.add(role)
            roles[role_data["name"]] = role

        await db.commit()
        print(f"✅ Created {len(roles)} roles")
        return roles

    async def seed_role_permissions(
        self, db: AsyncSession, roles: Dict[str, Role], permissions: List[Permission]
    ) -> None:
        """Seed role-permission relationships.

        Args:
            db: Database session
            roles: Dictionary of roles
            permissions: List of permissions

        Returns:
            None
        """
        perm_lookup = {perm.code: perm for perm in permissions}

        # Super Admin - All permissions
        for perm in permissions:
            role_perm = RolePermission(
                role_id=roles["super_admin"].id, permission_id=perm.id
            )
            db.add(role_perm)

        # Admin - All except impersonate
        admin_permissions = [p for p in permissions if p.code != "user.impersonate"]
        for perm in admin_permissions:
            role_perm = RolePermission(role_id=roles["admin"].id, permission_id=perm.id)
            db.add(role_perm)

        # Support permissions
        support_perms = [
            "user.read",
            "store.read",
            "product.read",
            "category.read",
            "order.read",
            "order.update",
            "inventory.read",
        ]
        for perm_code in support_perms:
            role_perm = RolePermission(
                role_id=roles["support"].id, permission_id=perm_lookup[perm_code].id
            )
            db.add(role_perm)

        # Store Owner permissions
        store_owner_perms = [
            "store.read",
            "store.update",
            "product.read",
            "product.create",
            "product.update",
            "product.delete",
            "category.read",
            "category.create",
            "category.update",
            "category.delete",
            "order.read",
            "order.create",
            "order.update",
            "inventory.read",
            "inventory.update",
            "analytics.read",
        ]
        for perm_code in store_owner_perms:
            role_perm = RolePermission(
                role_id=roles["store_owner"].id, permission_id=perm_lookup[perm_code].id
            )
            db.add(role_perm)

        # Store Manager permissions
        store_manager_perms = [
            "store.read",
            "product.read",
            "product.create",
            "product.update",
            "category.read",
            "category.create",
            "category.update",
            "order.read",
            "order.create",
            "order.update",
            "inventory.read",
            "inventory.update",
            "analytics.read",
        ]
        for perm_code in store_manager_perms:
            role_perm = RolePermission(
                role_id=roles["store_manager"].id,
                permission_id=perm_lookup[perm_code].id,
            )
            db.add(role_perm)

        # Store Staff permissions
        store_staff_perms = [
            "store.read",
            "product.read",
            "category.read",
            "order.read",
            "order.update",
            "inventory.read",
            "inventory.update",
        ]
        for perm_code in store_staff_perms:
            role_perm = RolePermission(
                role_id=roles["store_staff"].id, permission_id=perm_lookup[perm_code].id
            )
            db.add(role_perm)

        # Store Viewer permissions
        store_viewer_perms = [
            "store.read",
            "product.read",
            "category.read",
            "order.read",
            "inventory.read",
            "analytics.read",
        ]
        for perm_code in store_viewer_perms:
            role_perm = RolePermission(
                role_id=roles["store_viewer"].id,
                permission_id=perm_lookup[perm_code].id,
            )
            db.add(role_perm)

        # Premium Customer permissions
        premium_customer_perms = [
            "store.read",
            "product.read",
            "category.read",
            "order.read",
            "order.create",
            "analytics.read",
        ]
        for perm_code in premium_customer_perms:
            role_perm = RolePermission(
                role_id=roles["premium_customer"].id,
                permission_id=perm_lookup[perm_code].id,
            )
            db.add(role_perm)

        # Customer permissions
        customer_perms = [
            "store.read",
            "product.read",
            "category.read",
            "order.read",
            "order.create",
        ]
        for perm_code in customer_perms:
            role_perm = RolePermission(
                role_id=roles["customer"].id, permission_id=perm_lookup[perm_code].id
            )
            db.add(role_perm)

        await db.commit()
        print("✅ Created role-permission relationships")

    async def seed_users(
        self, db: AsyncSession, roles: Dict[str, Role]
    ) -> Dict[str, User]:
        """Seed users data.

        Args:
            db: Database session
            roles: Dictionary of roles

        Returns:
            Dict[str, User]: Dictionary of created users
        """
        password_hash = self._hash_password("password123")

        users_data = [
            # Super User
            {
                "first_name": "System",
                "last_name": "Administrator",
                "email": "superadmin@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 5,
            },
            # Admins
            {
                "first_name": "Admin",
                "last_name": "One",
                "email": "admin1@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 3,
            },
            {
                "first_name": "Admin",
                "last_name": "Two",
                "email": "admin2@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 3,
            },
            # Support Staff
            {
                "first_name": "Support",
                "last_name": "Agent",
                "email": "support@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 2,
            },
            # Store Owners
            {
                "first_name": "Tech",
                "last_name": "StoreOwner",
                "email": "techowner@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 3,
            },
            {
                "first_name": "Fashion",
                "last_name": "StoreOwner",
                "email": "fashionowner@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 3,
            },
            {
                "first_name": "Home",
                "last_name": "StoreOwner",
                "email": "homeowner@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 3,
            },
            # Store Managers
            {
                "first_name": "Tech",
                "last_name": "Manager",
                "email": "techmanager@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 2,
            },
            {
                "first_name": "Fashion",
                "last_name": "Manager",
                "email": "fashionmanager@example.com",
                "password_hash": password_hash,
                "is_active": True,
                "max_session": 2,
            },
        ]

        # Add customers (9 customers)
        for i in range(1, 10):
            users_data.append(
                {
                    "first_name": f"Customer",
                    "last_name": f"Cus",
                    "email": f"customer{i}@example.com",
                    "password_hash": password_hash,
                    "is_active": True,
                    "max_session": 1,
                }
            )

        # Add premium customers
        for i in range(1, 4):
            users_data.append(
                {
                    "first_name": f"Premium",
                    "last_name": f"Cus",
                    "email": f"premium{i}@example.com",
                    "password_hash": password_hash,
                    "is_active": True,
                    "max_session": 2,
                }
            )

        users = {}
        for user_data in users_data:
            user = User(**user_data)
            db.add(user)
            users[user_data["email"]] = user

        await db.commit()
        print(f"✅ Created {len(users)} users")
        return users

    async def seed_user_roles(
        self, db: AsyncSession, users: Dict[str, User], roles: Dict[str, Role]
    ) -> None:
        """Seed user-role relationships.

        Args:
            db: Database session
            users: Dictionary of users
            roles: Dictionary of roles

        Returns:
            None
        """
        # Super Admin
        user_role = UserRole(
            user_id=users["superadmin@example.com"].id, role_id=roles["super_admin"].id
        )
        db.add(user_role)

        # Admins
        for email in ["admin1@example.com", "admin2@example.com"]:
            user_role = UserRole(user_id=users[email].id, role_id=roles["admin"].id)
            db.add(user_role)

        # Support
        user_role = UserRole(
            user_id=users["support@example.com"].id, role_id=roles["support"].id
        )
        db.add(user_role)

        # Store Owners
        user_role = UserRole(
            user_id=users["techowner@example.com"].id, role_id=roles["store_owner"].id
        )
        db.add(user_role)
        user_role = UserRole(
            user_id=users["fashionowner@example.com"].id,
            role_id=roles["store_owner"].id,
        )
        db.add(user_role)
        user_role = UserRole(
            user_id=users["homeowner@example.com"].id, role_id=roles["store_owner"].id
        )
        db.add(user_role)

        # Store Managers
        user_role = UserRole(
            user_id=users["techmanager@example.com"].id,
            role_id=roles["store_manager"].id,
        )
        db.add(user_role)
        user_role = UserRole(
            user_id=users["fashionmanager@example.com"].id,
            role_id=roles["store_manager"].id,
        )
        db.add(user_role)

        # Customers (regular)
        for i in range(1, 10):
            user_role = UserRole(
                user_id=users[f"customer{i}@example.com"].id,
                role_id=roles["customer"].id,
            )
            db.add(user_role)

        # Premium Customers
        for i in range(1, 4):
            user_role = UserRole(
                user_id=users[f"premium{i}@example.com"].id,
                role_id=roles["premium_customer"].id,
            )
            db.add(user_role)

        await db.commit()
        print("✅ Created user-role relationships")

    async def seed_stores(self, db: AsyncSession) -> Dict[str, Store]:
        """Seed stores data.

        Args:
            db: Database session

        Returns:
            Dict[str, Store]: Dictionary of created stores
        """
        stores_data = [
            {
                "identifier": "tech_haven",
                "name": "Tech Haven",
                "description": "Your one-stop shop for the latest technology and gadgets",
                "address": "123 Tech Street, Silicon Valley, CA",
                "phone": "+1-555-0101",
                "email": "info@techhaven.com",
                "website": "https://techhaven.com",
                "currency": "USD",
                "timezone": "America/Los_Angeles",
                "is_online": True,
                "max_products": 5000,
                "is_active": True,
            },
            {
                "identifier": "urban_style",
                "name": "Urban Style Fashion",
                "description": "Trendy fashion for the modern urban lifestyle",
                "address": "456 Fashion Ave, New York, NY",
                "phone": "+1-555-0102",
                "email": "hello@urbanstyle.com",
                "website": "https://urbanstyle.com",
                "currency": "USD",
                "timezone": "America/New_York",
                "is_online": True,
                "max_products": 3000,
                "is_active": True,
            },
            {
                "identifier": "home_essentials",
                "name": "Home Essentials",
                "description": "Everything you need for a comfortable and stylish home",
                "address": "789 Home Lane, Chicago, IL",
                "phone": "+1-555-0103",
                "email": "support@homeessentials.com",
                "website": "https://homeessentials.com",
                "currency": "USD",
                "timezone": "America/Chicago",
                "is_online": True,
                "max_products": 2000,
                "is_active": True,
            },
        ]

        stores = {}
        for store_data in stores_data:
            resource = Resource(
                type="store",
                identifier=store_data["identifier"],
                name=store_data["name"],
                description=store_data["description"],
                is_active=store_data["is_active"],
            )
            db.add(resource)
            await db.flush()

            store = Store(
                resource_id=resource.id,
                address=store_data["address"],
                phone=store_data["phone"],
                email=store_data["email"],
                website=store_data["website"],
                currency=store_data["currency"],
                timezone=store_data["timezone"],
                is_online=store_data["is_online"],
                max_products=store_data["max_products"],
            )
            db.add(store)
            stores[store_data["identifier"]] = store

        await db.commit()
        print(f"✅ Created {len(stores)} stores")
        return stores

    async def seed_store_user_relationships(
        self,
        db: AsyncSession,
        users: Dict[str, User],
        stores: Dict[str, Store],
        roles: Dict[str, Role],
    ) -> None:
        """Seed store-specific user roles.

        Args:
            db: Database session
            users: Dictionary of users
            stores: Dictionary of stores
            roles: Dictionary of roles

        Returns:
            None
        """
        # Get resource IDs for stores
        resource_repo = ResourceRepository(db)
        tech_resource = await resource_repo.get_by_type_and_identifier(
            "store", "tech_haven"
        )
        fashion_resource = await resource_repo.get_by_type_and_identifier(
            "store", "urban_style"
        )
        home_resource = await resource_repo.get_by_type_and_identifier(
            "store", "home_essentials"
        )

        # Tech Haven relationships
        user_role = UserRole(
            user_id=users["techowner@example.com"].id,
            role_id=roles["store_owner"].id,
            resource_id=tech_resource.id,
        )
        db.add(user_role)

        user_role = UserRole(
            user_id=users["techmanager@example.com"].id,
            role_id=roles["store_manager"].id,
            resource_id=tech_resource.id,
        )
        db.add(user_role)

        # Urban Style relationships
        user_role = UserRole(
            user_id=users["fashionowner@example.com"].id,
            role_id=roles["store_owner"].id,
            resource_id=fashion_resource.id,
        )
        db.add(user_role)

        user_role = UserRole(
            user_id=users["fashionmanager@example.com"].id,
            role_id=roles["store_manager"].id,
            resource_id=fashion_resource.id,
        )
        db.add(user_role)

        # Home Essentials relationships
        user_role = UserRole(
            user_id=users["homeowner@example.com"].id,
            role_id=roles["store_owner"].id,
            resource_id=home_resource.id,
        )
        db.add(user_role)

        # Add some store staff randomly
        staff_emails = [
            "customer1@example.com",
            "customer4@example.com",
            "customer7@example.com",
        ]
        store_resources = [tech_resource, fashion_resource, home_resource]

        for email in staff_emails:
            store_resource = random.choice(store_resources)
            user_role = UserRole(
                user_id=users[email].id,
                role_id=roles["store_staff"].id,
                resource_id=store_resource.id,
            )
            db.add(user_role)

        await db.commit()
        print("✅ Created store-user relationships")

    async def seed_categories(
        self, db: AsyncSession, stores: Dict[str, Store]
    ) -> Dict[str, Category]:
        """Seed categories data.

        Args:
            db: Database session
            stores: Dictionary of stores

        Returns:
            Dict[str, Category]: Dictionary of created categories
        """
        categories_data = {
            "tech_haven": [
                {
                    "name": "Laptops",
                    "slug": "laptops",
                    "description": "High-performance laptops",
                    "sort_order": 1,
                },
                {
                    "name": "Smartphones",
                    "slug": "smartphones",
                    "description": "Latest smartphones",
                    "sort_order": 2,
                },
                {
                    "name": "Tablets",
                    "slug": "tablets",
                    "description": "Tablets and e-readers",
                    "sort_order": 3,
                },
                {
                    "name": "Accessories",
                    "slug": "accessories",
                    "description": "Tech accessories",
                    "sort_order": 4,
                },
            ],
            "urban_style": [
                {
                    "name": "Men's Clothing",
                    "slug": "mens-clothing",
                    "description": "Men's fashion",
                    "sort_order": 1,
                },
                {
                    "name": "Women's Clothing",
                    "slug": "womens-clothing",
                    "description": "Women's fashion",
                    "sort_order": 2,
                },
                {
                    "name": "Shoes",
                    "slug": "shoes",
                    "description": "Footwear",
                    "sort_order": 3,
                },
                {
                    "name": "Accessories",
                    "slug": "fashion-accessories",
                    "description": "Fashion accessories",
                    "sort_order": 4,
                },
            ],
            "home_essentials": [
                {
                    "name": "Furniture",
                    "slug": "furniture",
                    "description": "Home furniture",
                    "sort_order": 1,
                },
                {
                    "name": "Kitchen",
                    "slug": "kitchen",
                    "description": "Kitchen supplies",
                    "sort_order": 2,
                },
                {
                    "name": "Bedding",
                    "slug": "bedding",
                    "description": "Bedding and linens",
                    "sort_order": 3,
                },
                {
                    "name": "Decor",
                    "slug": "decor",
                    "description": "Home decoration",
                    "sort_order": 4,
                },
            ],
        }

        categories = {}
        for store_identifier, store_categories in categories_data.items():
            store = stores[store_identifier]
            for cat_data in store_categories:
                cat_data["store_id"] = store.id
                category = Category(**cat_data)
                db.add(category)
                categories[f"{store_identifier}_{cat_data['slug']}"] = category

        await db.commit()
        print(f"✅ Created categories for all stores")
        return categories

    async def seed_products(
        self,
        db: AsyncSession,
        stores: Dict[str, Store],
        categories: Dict[str, Category],
    ) -> Dict[str, Product]:
        """Seed products data.

        Args:
            db: Database session
            stores: Dictionary of stores
            categories: Dictionary of categories

        Returns:
            Dict[str, Product]: Dictionary of created products
        """
        products_data = {
            "tech_haven": [
                {
                    "name": 'MacBook Pro 16"',
                    "sku": "MBP16-001",
                    "description": "Powerful laptop for professionals",
                    "price": 2399.99,
                    "cost_price": 1800.00,
                    "category_id": categories["tech_haven_laptops"].id,
                },
                {
                    "name": "iPhone 15 Pro",
                    "sku": "IP15P-001",
                    "description": "Latest iPhone with advanced camera",
                    "price": 999.99,
                    "cost_price": 750.00,
                    "category_id": categories["tech_haven_smartphones"].id,
                },
                {
                    "name": "iPad Air",
                    "sku": "IPA-001",
                    "description": "Versatile tablet for work and play",
                    "price": 599.99,
                    "cost_price": 450.00,
                    "category_id": categories["tech_haven_tablets"].id,
                },
            ],
            "urban_style": [
                {
                    "name": "Men's Casual Shirt",
                    "sku": "MCS-001",
                    "description": "Comfortable casual shirt",
                    "price": 49.99,
                    "cost_price": 25.00,
                    "category_id": categories["urban_style_mens-clothing"].id,
                },
                {
                    "name": "Women's Summer Dress",
                    "sku": "WSD-001",
                    "description": "Elegant summer dress",
                    "price": 79.99,
                    "cost_price": 40.00,
                    "category_id": categories["urban_style_womens-clothing"].id,
                },
                {
                    "name": "Running Shoes",
                    "sku": "RS-001",
                    "description": "Lightweight running shoes",
                    "price": 89.99,
                    "cost_price": 45.00,
                    "category_id": categories["urban_style_shoes"].id,
                },
            ],
            "home_essentials": [
                {
                    "name": "Leather Sofa",
                    "sku": "LS-001",
                    "description": "Comfortable 3-seater sofa",
                    "price": 899.99,
                    "cost_price": 550.00,
                    "category_id": categories["home_essentials_furniture"].id,
                },
                {
                    "name": "Coffee Maker",
                    "sku": "CM-001",
                    "description": "Programmable coffee maker",
                    "price": 79.99,
                    "cost_price": 45.00,
                    "category_id": categories["home_essentials_kitchen"].id,
                },
                {
                    "name": "Queen Size Bed Set",
                    "sku": "QSBS-001",
                    "description": "Complete queen size bedding set",
                    "price": 129.99,
                    "cost_price": 70.00,
                    "category_id": categories["home_essentials_bedding"].id,
                },
            ],
        }

        products = {}
        for store_identifier, store_products in products_data.items():
            store = stores[store_identifier]
            for prod_data in store_products:
                prod_data["store_id"] = store.id
                product = Product(**prod_data)
                db.add(product)
                products[prod_data["sku"]] = product

        await db.commit()
        print(f"✅ Created products for all stores")
        return products

    async def seed_inventory(
        self, db: AsyncSession, products: Dict[str, Product]
    ) -> None:
        """Seed inventory data.

        Args:
            db: Database session
            products: Dictionary of products

        Returns:
            None
        """
        for product in products.values():
            inventory = Inventory(
                product_id=product.id,
                store_id=product.store_id,
                quantity=random.randint(5, 100),
                low_stock_threshold=10,
                reorder_quantity=25,
            )
            db.add(inventory)

        await db.commit()
        print("✅ Created inventory records")

    async def seed_orders(
        self,
        db: AsyncSession,
        stores: Dict[str, Store],
        users: Dict[str, User],
        products: Dict[str, Product],
    ) -> None:
        """Seed orders data.

        Args:
            db: Database session
            stores: Dictionary of stores
            users: Dictionary of users
            products: Dictionary of products

        Returns:
            None
        """
        orders_created = 0
        for store_identifier, store in stores.items():
            store_products = [p for p in products.values() if p.store_id == store.id]

            for order_num in range(1, random.randint(5, 8)):
                customer_num = random.randint(1, 9)
                customer_email = f"customer{customer_num}@example.com"

                order = Order(
                    order_number=f"{store_identifier.upper()}-{order_num:04d}",
                    store_id=store.id,
                    user_id=users[customer_email].id,
                    customer_email=customer_email,
                    customer_phone=f"+1-555-{random.randint(1000, 9999)}",
                    status=random.choice(
                        ["pending", "confirmed", "processing", "shipped", "delivered"]
                    ),
                    total_amount=0,
                    tax_amount=0,
                    shipping_amount=9.99,
                    discount_amount=0,
                    final_amount=0,
                    payment_method=random.choice(
                        ["credit_card", "paypal", "apple_pay"]
                    ),
                    payment_status=random.choice(["pending", "paid", "failed"]),
                    shipping_address=f"{random.randint(100, 999)} Main St, City, State {random.randint(10000, 99999)}",
                )
                db.add(order)
                await db.flush()

                order_items = random.sample(store_products, random.randint(1, 3))
                order_total = 0

                for product in order_items:
                    quantity = random.randint(1, 2)
                    item_total = product.price * quantity
                    order_total += item_total

                    order_item = OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=product.price,
                        total_price=item_total,
                    )
                    db.add(order_item)

                order.total_amount = float(order_total)
                order.tax_amount = float(order_total * 0.08)
                order.final_amount = float(
                    order_total + order.tax_amount + order.shipping_amount
                )
                orders_created += 1

        await db.commit()
        print(f"✅ Created {orders_created} orders with items")

    async def run_seed(self) -> None:
        """Run complete seed process.

        Returns:
            None
        """
        async with self.SessionLocal() as db:
            try:
                print("🚀 Starting database seeding...")
                print("🗑️  Dropping existing tables...")
                await self.drop_tables()
                await self.init_db()

                # Seed core data
                permissions = await self.seed_permissions(db)
                roles = await self.seed_roles(db)
                await self.seed_role_permissions(db, roles, permissions)
                users = await self.seed_users(db, roles)
                await self.seed_user_roles(db, users, roles)

                # Seed store data
                stores = await self.seed_stores(db)
                await self.seed_store_user_relationships(db, users, stores, roles)
                categories = await self.seed_categories(db, stores)
                products = await self.seed_products(db, stores, categories)
                await self.seed_inventory(db, products)
                await self.seed_orders(db, stores, users, products)

                print("🎉 Database seeding completed successfully!")
                print("\n📊 Seed Summary:")
                print(f"   • {len(permissions)} permissions")
                print(f"   • {len(roles)} roles")
                print(f"   • {len(users)} users")
                print(f"   • {len(stores)} stores")
                print(f"   • {len(categories)} categories")
                print(f"   • {len(products)} products")
                print(f"   • Multiple orders with items")

                print("\n🔑 Test Login Credentials:")
                print("   Super Admin: superadmin@example.com / password123")
                print("   Admin: admin1@example.com / password123")
                print("   Store Owner: techowner@example.com / password123")
                print("   Customer: customer1@example.com / password123")

            except Exception as e:
                await db.rollback()
                print(f"❌ Seeding failed: {str(e)}")
                raise


async def main() -> None:
    """Main function to run seed.

    Returns:
        None
    """
    seeder = SeedData()
    await seeder.run_seed()


if __name__ == "__main__":
    asyncio.run(main())
