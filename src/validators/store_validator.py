import re
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


# Enums
class OrderStatus(str, Enum):
    """Order status enumeration."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus(str, Enum):
    """Payment status enumeration."""

    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


# Base Schemas
class StoreBase(BaseModel):
    """Base store schema with common store fields."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=100, description="Store name")
    address: Optional[str] = Field(None, max_length=500, description="Store address")
    phone: Optional[str] = Field(None, max_length=20, description="Store phone number")
    email: Optional[str] = Field(None, max_length=255, description="Store email")
    website: Optional[str] = Field(None, max_length=255, description="Store website")
    currency: str = Field(
        "USD", min_length=3, max_length=3, description="Currency code"
    )
    timezone: str = Field("UTC", description="Store timezone")
    is_online: bool = Field(True, description="Online store status")
    max_products: int = Field(
        1000, ge=1, le=100000, description="Maximum products allowed"
    )

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone number format."""
        if v and not re.match(r"^[\+]?[0-9\s\-\(\)]{10,20}$", v):
            raise ValueError("Invalid phone number format")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """Validate email format."""
        if v and not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Invalid email format")
        return v

    @field_validator("website")
    @classmethod
    def validate_website(cls, v: Optional[str]) -> Optional[str]:
        """Validate website URL format."""
        if v and not re.match(r"^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", v):
            raise ValueError("Invalid website URL format")
        return v

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        """Validate currency code."""
        if v and len(v) != 3:
            raise ValueError("Currency code must be 3 characters")
        return v.upper() if v else v


class ProductBase(BaseModel):
    """Base product schema with common product fields."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=200, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    sku: str = Field(
        ..., min_length=1, max_length=100, description="Stock keeping unit"
    )
    price: float = Field(..., gt=0, le=1000000, description="Product price")
    compare_at_price: Optional[float] = Field(
        None, gt=0, le=1000000, description="Original price for sales"
    )
    cost_price: Optional[float] = Field(
        None, gt=0, le=1000000, description="Cost price"
    )
    is_active: bool = Field(True, description="Product active status")
    is_digital: bool = Field(False, description="Digital product flag")
    weight: Optional[float] = Field(None, ge=0, le=1000, description="Weight in grams")
    dimensions: Optional[str] = Field(
        None, max_length=100, description="Product dimensions"
    )

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, v: str) -> str:
        """Validate SKU format."""
        if not re.match(r"^[A-Z0-9\-_]+$", v):
            raise ValueError(
                "SKU can only contain uppercase letters, numbers, hyphens, and underscores"
            )
        return v

    @field_validator("compare_at_price")
    @classmethod
    def validate_compare_at_price(
        cls, v: Optional[float], info: Any
    ) -> Optional[float]:
        """Validate compare_at_price is greater than price."""
        if v and "price" in info.data and v <= info.data["price"]:
            raise ValueError("Compare at price must be greater than current price")
        return v

    @field_validator("cost_price")
    @classmethod
    def validate_cost_price(cls, v: Optional[float], info: Any) -> Optional[float]:
        """Validate cost_price is less than price."""
        if v and "price" in info.data and v >= info.data["price"]:
            raise ValueError("Cost price must be less than selling price")
        return v

    @field_validator("dimensions")
    @classmethod
    def validate_dimensions(cls, v: Optional[str]) -> Optional[str]:
        """Validate dimensions format."""
        if v and not re.match(r"^\d+(\.\d+)?x\d+(\.\d+)?x\d+(\.\d+)?$", v):
            raise ValueError("Dimensions must be in format: lengthxwidthxheight")
        return v


class CategoryBase(BaseModel):
    """Base category schema with common category fields."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=100, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    slug: str = Field(..., min_length=1, max_length=100, description="Category slug")
    image_url: Optional[str] = Field(
        None, max_length=500, description="Category image URL"
    )
    is_active: bool = Field(True, description="Category active status")
    sort_order: int = Field(0, ge=0, le=1000, description="Sort order")

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        """Validate slug format."""
        if not re.match(r"^[a-z0-9\-]+$", v):
            raise ValueError(
                "Slug can only contain lowercase letters, numbers, and hyphens"
            )
        return v

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        """Validate image URL format."""
        if v and not re.match(
            r"^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/.*\.(jpg|jpeg|png|gif|webp)$", v
        ):
            raise ValueError("Invalid image URL format")
        return v


class InventoryBase(BaseModel):
    """Base inventory schema with common inventory fields."""

    model_config = ConfigDict(from_attributes=True)

    quantity: int = Field(0, ge=0, le=1000000, description="Current stock quantity")
    low_stock_threshold: int = Field(
        5, ge=0, le=10000, description="Low stock threshold"
    )
    reorder_quantity: int = Field(25, ge=1, le=100000, description="Reorder quantity")


class OrderBase(BaseModel):
    """Base order schema with common order fields."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    customer_email: str = Field(..., max_length=255, description="Customer email")
    customer_phone: Optional[str] = Field(
        None, max_length=20, description="Customer phone"
    )
    shipping_address: Optional[str] = Field(None, description="Shipping address")
    billing_address: Optional[str] = Field(None, description="Billing address")
    payment_method: Optional[str] = Field(
        None, max_length=50, description="Payment method"
    )
    notes: Optional[str] = Field(None, description="Order notes")

    @field_validator("customer_email")
    @classmethod
    def validate_customer_email(cls, v: str) -> str:
        """Validate customer email format."""
        if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Invalid customer email format")
        return v

    @field_validator("customer_phone")
    @classmethod
    def validate_customer_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate customer phone format."""
        if v and not re.match(r"^[\+]?[0-9\s\-\(\)]{10,20}$", v):
            raise ValueError("Invalid customer phone format")
        return v


# Request Schemas
class StoreCreate(StoreBase):
    """Store creation request schema."""

    identifier: str = Field(
        ..., min_length=1, max_length=100, description="Store identifier"
    )

    @field_validator("identifier")
    @classmethod
    def validate_identifier(cls, v: str) -> str:
        """Validate store identifier format."""
        if not re.match(r"^[a-z][a-z0-9_]*$", v):
            raise ValueError(
                "Store identifier can only contain lowercase letters, numbers, and underscores"
            )
        return v


class StoreUpdate(BaseModel):
    """Store update request schema."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Store name"
    )
    address: Optional[str] = Field(None, max_length=500, description="Store address")
    phone: Optional[str] = Field(None, max_length=20, description="Store phone number")
    email: Optional[str] = Field(None, max_length=255, description="Store email")
    website: Optional[str] = Field(None, max_length=255, description="Store website")
    currency: Optional[str] = Field(
        None, min_length=3, max_length=3, description="Currency code"
    )
    timezone: Optional[str] = Field(None, description="Store timezone")
    is_online: Optional[bool] = Field(None, description="Online store status")
    max_products: Optional[int] = Field(
        None, ge=1, le=100000, description="Maximum products allowed"
    )
    is_active: Optional[bool] = Field(None, description="Store active status")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone number format."""
        if v and not re.match(r"^[\+]?[0-9\s\-\(\)]{10,20}$", v):
            raise ValueError("Invalid phone number format")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """Validate email format."""
        if v and not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Invalid email format")
        return v

    @field_validator("website")
    @classmethod
    def validate_website(cls, v: Optional[str]) -> Optional[str]:
        """Validate website URL format."""
        if v and not re.match(r"^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", v):
            raise ValueError("Invalid website URL format")
        return v

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: Optional[str]) -> Optional[str]:
        """Validate currency code."""
        if v and len(v) != 3:
            raise ValueError("Currency code must be 3 characters")
        return v.upper() if v else v


class ProductCreate(ProductBase):
    """Product creation request schema."""

    store_id: int = Field(..., gt=0, description="Store ID")
    category_id: Optional[int] = Field(None, gt=0, description="Category ID")


class ProductUpdate(BaseModel):
    """Product update request schema."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(
        None, min_length=1, max_length=200, description="Product name"
    )
    description: Optional[str] = Field(None, description="Product description")
    price: Optional[float] = Field(None, gt=0, le=1000000, description="Product price")
    compare_at_price: Optional[float] = Field(
        None, gt=0, le=1000000, description="Original price for sales"
    )
    cost_price: Optional[float] = Field(
        None, gt=0, le=1000000, description="Cost price"
    )
    is_active: Optional[bool] = Field(None, description="Product active status")
    is_digital: Optional[bool] = Field(None, description="Digital product flag")
    weight: Optional[float] = Field(None, ge=0, le=1000, description="Weight in grams")
    dimensions: Optional[str] = Field(
        None, max_length=100, description="Product dimensions"
    )
    category_id: Optional[int] = Field(None, gt=0, description="Category ID")

    @field_validator("compare_at_price")
    @classmethod
    def validate_compare_at_price(
        cls, v: Optional[float], info: Any
    ) -> Optional[float]:
        """Validate compare_at_price is greater than price."""
        if (
            v
            and "price" in info.data
            and info.data["price"]
            and v <= info.data["price"]
        ):
            raise ValueError("Compare at price must be greater than current price")
        return v

    @field_validator("cost_price")
    @classmethod
    def validate_cost_price(cls, v: Optional[float], info: Any) -> Optional[float]:
        """Validate cost_price is less than price."""
        if (
            v
            and "price" in info.data
            and info.data["price"]
            and v >= info.data["price"]
        ):
            raise ValueError("Cost price must be less than selling price")
        return v

    @field_validator("dimensions")
    @classmethod
    def validate_dimensions(cls, v: Optional[str]) -> Optional[str]:
        """Validate dimensions format."""
        if v and not re.match(r"^\d+(\.\d+)?x\d+(\.\d+)?x\d+(\.\d+)?$", v):
            raise ValueError("Dimensions must be in format: lengthxwidthxheight")
        return v


class CategoryCreate(CategoryBase):
    """Category creation request schema."""

    store_id: int = Field(..., gt=0, description="Store ID")
    parent_id: Optional[int] = Field(None, gt=0, description="Parent category ID")


class CategoryUpdate(BaseModel):
    """Category update request schema."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Category name"
    )
    description: Optional[str] = Field(None, description="Category description")
    slug: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Category slug"
    )
    image_url: Optional[str] = Field(
        None, max_length=500, description="Category image URL"
    )
    is_active: Optional[bool] = Field(None, description="Category active status")
    sort_order: Optional[int] = Field(None, ge=0, le=1000, description="Sort order")
    parent_id: Optional[int] = Field(None, gt=0, description="Parent category ID")

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: Optional[str]) -> Optional[str]:
        """Validate slug format."""
        if v and not re.match(r"^[a-z0-9\-]+$", v):
            raise ValueError(
                "Slug can only contain lowercase letters, numbers, and hyphens"
            )
        return v

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        """Validate image URL format."""
        if v and not re.match(
            r"^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/.*\.(jpg|jpeg|png|gif|webp)$", v
        ):
            raise ValueError("Invalid image URL format")
        return v


class InventoryCreate(InventoryBase):
    """Inventory creation request schema."""

    product_id: int = Field(..., gt=0, description="Product ID")
    store_id: int = Field(..., gt=0, description="Store ID")


class InventoryUpdate(BaseModel):
    """Inventory update request schema."""

    model_config = ConfigDict(from_attributes=True)

    quantity: Optional[int] = Field(
        None, ge=0, le=1000000, description="Current stock quantity"
    )
    low_stock_threshold: Optional[int] = Field(
        None, ge=0, le=10000, description="Low stock threshold"
    )
    reorder_quantity: Optional[int] = Field(
        None, ge=1, le=100000, description="Reorder quantity"
    )


class OrderCreate(OrderBase):
    """Order creation request schema."""

    store_id: int = Field(..., gt=0, description="Store ID")
    user_id: Optional[int] = Field(
        None, gt=0, description="User ID for registered customers"
    )
    items: List[Dict[str, Any]] = Field(..., min_length=1, description="Order items")

    @field_validator("items")
    @classmethod
    def validate_order_items(cls, v: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate order items structure."""
        for item in v:
            if "product_id" not in item or "quantity" not in item:
                raise ValueError("Order items must contain product_id and quantity")
            if item["quantity"] < 1:
                raise ValueError("Order item quantity must be at least 1")
        return v


class OrderUpdate(BaseModel):
    """Order update request schema."""

    model_config = ConfigDict(str_strip_whitespace=True)

    status: Optional[OrderStatus] = Field(None, description="Order status")
    customer_email: Optional[str] = Field(
        None, max_length=255, description="Customer email"
    )
    customer_phone: Optional[str] = Field(
        None, max_length=20, description="Customer phone"
    )
    shipping_address: Optional[str] = Field(None, description="Shipping address")
    billing_address: Optional[str] = Field(None, description="Billing address")
    payment_method: Optional[str] = Field(
        None, max_length=50, description="Payment method"
    )
    payment_status: Optional[PaymentStatus] = Field(None, description="Payment status")
    notes: Optional[str] = Field(None, description="Order notes")

    @field_validator("customer_email")
    @classmethod
    def validate_customer_email(cls, v: Optional[str]) -> Optional[str]:
        """Validate customer email format."""
        if v and not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Invalid customer email format")
        return v

    @field_validator("customer_phone")
    @classmethod
    def validate_customer_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate customer phone format."""
        if v and not re.match(r"^[\+]?[0-9\s\-\(\)]{10,20}$", v):
            raise ValueError("Invalid customer phone format")
        return v


class OrderItemCreate(BaseModel):
    """Order item creation request schema."""

    product_id: int = Field(..., gt=0, description="Product ID")
    quantity: int = Field(..., gt=0, le=1000, description="Item quantity")
    unit_price: Optional[float] = Field(
        None, gt=0, le=1000000, description="Unit price"
    )


class OrderItemUpdate(BaseModel):
    """Order item update request schema."""

    quantity: Optional[int] = Field(None, gt=0, le=1000, description="Item quantity")
    unit_price: Optional[float] = Field(
        None, gt=0, le=1000000, description="Unit price"
    )


# Response Schemas
class StoreResponse(StoreBase):
    """Store response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Store ID")
    identifier: str = Field(..., description="Store identifier")
    type: str = Field("store", description="Resource type")
    is_active: bool = Field(..., description="Store active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")
    product_count: int = Field(0, description="Number of products")
    category_count: int = Field(0, description="Number of categories")


class ProductResponse(ProductBase):
    """Product response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Product ID")
    store_id: int = Field(..., description="Store ID")
    category_id: Optional[int] = Field(None, description="Category ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")
    current_stock: int = Field(0, description="Current inventory quantity")
    category_name: Optional[str] = Field(None, description="Category name")
    store_name: Optional[str] = Field(None, description="Store name")
    is_low_stock: bool = Field(False, description="Low stock status")
    is_out_of_stock: bool = Field(False, description="Out of stock status")


class CategoryResponse(CategoryBase):
    """Category response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Category ID")
    store_id: int = Field(..., description="Store ID")
    parent_id: Optional[int] = Field(None, description="Parent category ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")
    parent_name: Optional[str] = Field(None, description="Parent category name")
    children_count: int = Field(0, description="Number of child categories")
    products_count: int = Field(0, description="Number of products in category")
    store_name: Optional[str] = Field(None, description="Store name")


class InventoryResponse(InventoryBase):
    """Inventory response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Inventory ID")
    product_id: int = Field(..., description="Product ID")
    store_id: int = Field(..., description="Store ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")
    product_name: Optional[str] = Field(None, description="Product name")
    store_name: Optional[str] = Field(None, description="Store name")
    is_low_stock: bool = Field(..., description="Low stock status")
    is_out_of_stock: bool = Field(..., description="Out of stock status")


class OrderItemResponse(BaseModel):
    """Order item response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Order item ID")
    order_id: int = Field(..., description="Order ID")
    product_id: int = Field(..., description="Product ID")
    quantity: int = Field(..., description="Item quantity")
    unit_price: float = Field(..., description="Unit price")
    total_price: float = Field(..., description="Total price")
    product_name: Optional[str] = Field(None, description="Product name")
    product_sku: Optional[str] = Field(None, description="Product SKU")


class OrderResponse(OrderBase):
    """Order response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Order ID")
    order_number: str = Field(..., description="Order number")
    store_id: int = Field(..., description="Store ID")
    user_id: Optional[int] = Field(None, description="User ID")
    status: OrderStatus = Field(..., description="Order status")
    total_amount: float = Field(..., description="Total amount")
    tax_amount: float = Field(..., description="Tax amount")
    shipping_amount: float = Field(..., description="Shipping amount")
    discount_amount: float = Field(..., description="Discount amount")
    final_amount: float = Field(..., description="Final amount")
    payment_status: PaymentStatus = Field(..., description="Payment status")
    transaction_id: Optional[str] = Field(None, description="Transaction ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")
    paid_at: Optional[datetime] = Field(None, description="Payment timestamp")
    shipped_at: Optional[datetime] = Field(None, description="Shipping timestamp")
    items_count: int = Field(0, description="Number of items")
    items: List[OrderItemResponse] = Field([], description="Order items")
    store_name: Optional[str] = Field(None, description="Store name")
    customer_name: Optional[str] = Field(None, description="Customer name")


# List and Pagination Responses
class StoreListResponse(BaseModel):
    """Store list response schema."""

    stores: List[StoreResponse] = Field(..., description="List of stores")
    total: int = Field(..., ge=0, description="Total number of stores")


class ProductListResponse(BaseModel):
    """Product list response schema."""

    products: List[ProductResponse] = Field(..., description="List of products")
    total: int = Field(..., ge=0, description="Total number of products")
    filters: Optional[Dict[str, Any]] = Field(None, description="Applied filters")


class CategoryListResponse(BaseModel):
    """Category list response schema."""

    categories: List[CategoryResponse] = Field(..., description="List of categories")
    total: int = Field(..., ge=0, description="Total number of categories")


class OrderListResponse(BaseModel):
    """Order list response schema."""

    orders: List[OrderResponse] = Field(..., description="List of orders")
    total: int = Field(..., ge=0, description="Total number of orders")
    summary: Optional[Dict[str, Any]] = Field(
        None, description="Order summary statistics"
    )


# Analytics and Statistics
class StoreStatsResponse(BaseModel):
    """Store statistics response schema."""

    store_id: int = Field(..., description="Store ID")
    total_products: int = Field(0, description="Total products")
    active_products: int = Field(0, description="Active products")
    total_categories: int = Field(0, description="Total categories")
    total_orders: int = Field(0, description="Total orders")
    total_revenue: float = Field(0.0, description="Total revenue")
    pending_orders: int = Field(0, description="Pending orders")
    low_stock_products: int = Field(0, description="Low stock products")
    out_of_stock_products: int = Field(0, description="Out of stock products")


class SalesReportRequest(BaseModel):
    """Sales report request schema."""

    store_id: int = Field(..., gt=0, description="Store ID")
    start_date: Optional[datetime] = Field(None, description="Report start date")
    end_date: Optional[datetime] = Field(None, description="Report end date")
    group_by: str = Field("day", description="Group by: day, week, month")

    @field_validator("group_by")
    @classmethod
    def validate_group_by(cls, v: str) -> str:
        """Validate group_by parameter."""
        if v not in ["day", "week", "month"]:
            raise ValueError("Group by must be one of: day, week, month")
        return v

    @model_validator(mode="after")
    def validate_dates(self) -> "SalesReportRequest":
        """Validate date range."""
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("Start date must be before end date")
        return self


class SalesReportResponse(BaseModel):
    """Sales report response schema."""

    store_id: int = Field(..., description="Store ID")
    period: Dict[str, datetime] = Field(..., description="Report period")
    total_sales: float = Field(0.0, description="Total sales")
    total_orders: int = Field(0, description="Total orders")
    average_order_value: float = Field(0.0, description="Average order value")
    top_products: List[Dict[str, Any]] = Field(..., description="Top selling products")
    sales_data: List[Dict[str, Any]] = Field(..., description="Sales data by period")


# Search and Filter Schemas
class ProductSearchRequest(BaseModel):
    """Product search request schema."""

    query: Optional[str] = Field(None, description="Search query")
    store_id: Optional[int] = Field(None, gt=0, description="Store ID filter")
    category_id: Optional[int] = Field(None, gt=0, description="Category ID filter")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    in_stock: Optional[bool] = Field(None, description="In stock filter")
    is_active: Optional[bool] = Field(None, description="Active products filter")
    page: int = Field(1, ge=1, description="Page number")
    per_page: int = Field(20, ge=1, le=100, description="Items per page")
    sort_by: str = Field("name", description="Sort field")
    sort_order: str = Field("asc", description="Sort order")

    @field_validator("sort_by")
    @classmethod
    def validate_sort_by(cls, v: str) -> str:
        """Validate sort_by parameter."""
        valid_fields = ["name", "price", "created_at", "updated_at"]
        if v not in valid_fields:
            raise ValueError(f'Sort by must be one of: {", ".join(valid_fields)}')
        return v

    @field_validator("sort_order")
    @classmethod
    def validate_sort_order(cls, v: str) -> str:
        """Validate sort_order parameter."""
        if v not in ["asc", "desc"]:
            raise ValueError("Sort order must be asc or desc")
        return v

    @model_validator(mode="after")
    def validate_price_range(self) -> "ProductSearchRequest":
        """Validate price range."""
        if self.min_price and self.max_price and self.min_price > self.max_price:
            raise ValueError("Minimum price must be less than maximum price")
        return self


class BulkInventoryUpdate(BaseModel):
    """Bulk inventory update request schema."""

    updates: List[Dict[str, Any]] = Field(
        ..., min_length=1, description="Inventory updates"
    )

    @field_validator("updates")
    @classmethod
    def validate_updates(cls, v: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate bulk update structure."""
        for update in v:
            if "product_id" not in update:
                raise ValueError("Each update must contain product_id")
            if (
                "quantity" not in update
                and "low_stock_threshold" not in update
                and "reorder_quantity" not in update
            ):
                raise ValueError(
                    "Each update must contain at least one field to update"
                )
        return v


class ImportProductsRequest(BaseModel):
    """Import products request schema."""

    store_id: int = Field(..., gt=0, description="Store ID")
    products_data: List[Dict[str, Any]] = Field(
        ..., min_length=1, description="Products data"
    )
    overwrite_existing: bool = Field(False, description="Overwrite existing products")
    category_map: Optional[Dict[str, int]] = Field(None, description="Category mapping")


class ExportProductsRequest(BaseModel):
    """Export products request schema."""

    store_id: int = Field(..., gt=0, description="Store ID")
    format: str = Field("csv", description="Export format")
    include_inventory: bool = Field(True, description="Include inventory data")
    include_images: bool = Field(False, description="Include image URLs")

    @field_validator("format")
    @classmethod
    def validate_format(cls, v: str) -> str:
        """Validate export format."""
        if v not in ["csv", "json", "excel"]:
            raise ValueError("Format must be one of: csv, json, excel")
        return v
