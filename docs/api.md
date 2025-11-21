# API Documentation

## 🔐 Authentication Endpoints

### Register New User

`POST /api/auth/register`

**Request Body:**

```json
{
  "first_name": "John",
  "last_name": "Doe",
  "middle_name": "Don",
  "email": "john@example.com",
  "password": "securepassword123",
  "confirm_password": "securepassword123"
}
```

**Response:**

```json
{
  "user": {
    "id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "middle_name": "Don",
    "email": "john@example.com",
    "is_active": true,
    "max_session": 5,
    "last_login": "2025-11-20T19:46:39.315034",
    "created_at": "2025-11-20T19:45:30.250521Z",
    "updated_at": null
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "Bearer"
}
```

### User Login

`POST /api/auth/login`

**Request Body:**

```json
{
  "email": "john@example.com",
  "password": "securepassword123"
}
```

### Refresh Token

`POST /api/auth/refresh-token`

**Request Body:**

```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Get User Profile

`GET /api/auth/profile`

**Headers:**

```
Authorization: Bearer <access_token>
```

## 🏪 Store Management Endpoints

### Get Accessible Stores

`GET /api/stores`

Returns all stores the current user has access to based on their permissions.

### Get Store Details

`GET /api/stores/{store_code}`

**Required Permission:** `store.read` on the specific store

### Create Store

`POST /api/stores`

**Required Permission:** `store.create` (global)

**Request Body:**

```json
{
  "code": "downtown",
  "name": "Downtown Store",
  "description": "Main downtown location",
  "address": "123 Main St",
  "phone": "+1234567890"
}
```

## 📦 Product Management Endpoints

### Get Store Products

`GET /api/stores/{store_code}/products`

**Required Permission:** `product.read` on the specific store

**Query Parameters:**

- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 10, max: 100)
- `search` (optional): Search in product name/description
- `category_id` (optional): Filter by category

### Create Product

`POST /api/stores/{store_code}/products`

**Required Permission:** `product.create` on the specific store

**Request Body:**

```json
{
  "name": "iPhone 14",
  "description": "Latest smartphone",
  "sku": "IPH14-128-BLK",
  "price": 999.99,
  "category_id": 1
}
```

### Update Product

`PUT /api/stores/{store_code}/products/{product_id}`

**Required Permission:** `product.update` on the specific store

## 📊 Order Management Endpoints

### Get Store Orders

`GET /api/stoutes/{store_code}/orders`

**Required Permission:** `order.read` on the specific store

### Create Order

`POST /api/stores/{store_code}/orders`

**Request Body:**

```json
{
  "customer_email": "customer@example.com",
  "items": [
    {
      "product_id": 1,
      "quantity": 2,
      "unit_price": 999.99
    }
  ],
  "shipping_address": "456 Customer Ave"
}
```

### Process Order

`POST /api/stores/{store_code}/orders/{order_id}/process`

**Required Permission:** `order.process` on the specific store

## 👥 User Management Endpoints (Admin)

### Get All Users

`GET /api/admin/users`

**Required Permission:** `user.manage` (global)

### Create User

`POST /api/admin/users`

**Required Permission:** `user.create` (global)

### Assign Role to User

`POST /api/admin/users/{user_id}/roles`

**Required Permission:** `role.manage` (global)

**Request Body:**

```json
{
  "role_id": 2,
  "resource_type": "store",
  "resource_identifier": "store_downtown"
}
```

## 🛡️ Role & Permission Management (Admin)

### Get All Permissions

`GET /api/admin/permissions`

**Required Permission:** `permission.read` (global)

### Create Permission

`POST /api/admin/permissions`

**Required Permission:** `permission.create` (global)

### Get All Roles

`GET /api/admin/roles`

**Required Permission:** `role.read` (global)

### Assign Permission to Role

`POST /api/admin/roles/{role_id}/permissions`

**Required Permission:** `role.manage` (global)

## 🔍 Common Response Formats

### Success Response

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": { ... }
}
```

### Error Response

```json
{
  "success": false,
  "message": "Error description",
  "error": "Detailed error information"
}
```

### Paginated Response

```json
{
  "success": true,
  "message": "Data retrieved successfully",
  "data": [ ... ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 100,
    "total_pages": 10,
    "has_next": true,
    "has_prev": false
  }
}
```

## 🔒 Permission Requirements Summary

| Endpoint                                       | Method  | Required Permission       | Resource Context |
| ---------------------------------------------- | ------- | ------------------------- | ---------------- |
| `/api/auth/*`                                  | Various | None                      | None             |
| `/api/stores/{store_code}/*`                   | GET     | `store.read`              | Specific store   |
| `/api/stores/{store_code}/products`            | POST    | `product.create`          | Specific store   |
| `/api/stores/{store_code}/products/{id}`       | PUT     | `product.update`          | Specific store   |
| `/api/stores/{store_code}/orders`              | GET     | `order.read`              | Specific store   |
| `/api/stores/{store_code}/orders/{id}/process` | POST    | `order.process`           | Specific store   |
| `/api/admin/*`                                 | Various | Various admin permissions | Global           |

All protected endpoints require a valid JWT token in the Authorization header.
