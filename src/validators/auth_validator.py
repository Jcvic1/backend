import re
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


# Base Schemas
class UserBase(BaseModel):
    """Base user schema with common user fields."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    email: EmailStr = Field(..., description="User email address")
    first_name: str = Field(
        ..., min_length=1, max_length=50, description="User first name"
    )
    last_name: str = Field(
        ..., min_length=1, max_length=50, description="User last name"
    )
    middle_name: Optional[str] = Field(
        None, min_length=1, max_length=50, description="User middle name"
    )

    @field_validator("first_name", "last_name", "middle_name")
    @classmethod
    def validate_name_fields(cls, v: Optional[str]) -> Optional[str]:
        """Validate name fields contain only letters and basic punctuation."""
        if v and not re.match(r"^[a-zA-Z\s\-\.\']+$", v):
            raise ValueError(
                "Name can only contain letters, spaces, hyphens, dots, and apostrophes"
            )
        return v


class UserUpdateBase(BaseModel):
    """Base schema for user updates with optional fields."""

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    email: Optional[EmailStr] = Field(None, description="User email address")
    first_name: Optional[str] = Field(
        None, min_length=1, max_length=50, description="User first name"
    )
    last_name: Optional[str] = Field(
        None, min_length=1, max_length=50, description="User last name"
    )
    middle_name: Optional[str] = Field(
        None, min_length=1, max_length=50, description="User middle name"
    )

    @field_validator("first_name", "last_name", "middle_name")
    @classmethod
    def validate_name_fields(cls, v: Optional[str]) -> Optional[str]:
        """Validate name fields contain only letters and basic punctuation."""
        if v and not re.match(r"^[a-zA-Z\s\-\.\']+$", v):
            raise ValueError(
                "Name can only contain letters, spaces, hyphens, dots, and apostrophes"
            )
        return v


class TokenBase(BaseModel):
    """Base token schema."""

    token_type: str = Field("bearer", description="Type of token")


# Request Schemas
class UserRegister(UserBase):
    """User registration request schema."""

    password: str = Field(
        ..., min_length=8, max_length=100, description="User password"
    )
    confirm_password: str = Field(
        ..., min_length=8, max_length=100, description="Password confirmation"
    )

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets security requirements."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError("Password must contain at least one special character")
        return v

    @model_validator(mode="after")
    def validate_passwords_match(self) -> "UserRegister":
        """Validate that password and confirm_password match."""
        if (
            self.password
            and self.confirm_password
            and self.password != self.confirm_password
        ):
            raise ValueError("Passwords do not match")
        return self


class Login(BaseModel):
    """Base login schema."""

    email: EmailStr = Field(..., description="User email address")


class UserLogin(Login):
    """User login with password schema."""

    password: str = Field(..., min_length=1, description="User password")


class UserLoginWithoutPassword(Login):
    """User login without password (for magic links, etc.)."""

    password: Optional[str] = Field(None, min_length=1, description="Optional password")


class UserUpdate(UserUpdateBase):
    """User update request schema."""

    is_active: Optional[bool] = Field(None, description="User active status")
    max_session: Optional[int] = Field(
        None, ge=1, le=10, description="Maximum concurrent sessions"
    )

    @field_validator("max_session")
    @classmethod
    def validate_max_session(cls, v: Optional[int]) -> Optional[int]:
        """Validate max_session is within reasonable limits."""
        if v is not None and (v < 1 or v > 10):
            raise ValueError("Max session must be between 1 and 10")
        return v


class ChangePassword(BaseModel):
    """Change password request schema."""

    current_password: str = Field(..., min_length=1, description="Current password")
    new_password: str = Field(
        ..., min_length=8, max_length=100, description="New password"
    )
    confirm_new_password: str = Field(
        ..., min_length=8, max_length=100, description="New password confirmation"
    )

    @field_validator("new_password")
    @classmethod
    def validate_new_password_strength(cls, v: str) -> str:
        """Validate new password meets security requirements."""
        if len(v) < 8:
            raise ValueError("New password must be at least 8 characters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("New password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("New password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("New password must contain at least one digit")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError("New password must contain at least one special character")
        return v

    @model_validator(mode="after")
    def validate_passwords_match(self) -> "ChangePassword":
        """Validate that new_password and confirm_new_password match."""
        if (
            self.new_password
            and self.confirm_new_password
            and self.new_password != self.confirm_new_password
        ):
            raise ValueError("New passwords do not match")

        if (
            self.new_password
            and self.current_password
            and self.new_password == self.current_password
        ):
            raise ValueError("New password must be different from current password")

        return self


class RefreshToken(BaseModel):
    """Refresh token request schema."""

    refresh_token: str = Field(..., min_length=1, description="Refresh token")


class LogoutRequest(BaseModel):
    """Logout request schema."""

    token: Optional[str] = Field(None, description="Specific token to logout")
    logout_all: bool = Field(False, description="Logout from all sessions")


class ForgotPasswordRequest(BaseModel):
    """Forgot password request schema."""

    email: EmailStr = Field(..., description="User email address")


class ResetPasswordRequest(BaseModel):
    """Reset password request schema."""

    token: str = Field(..., min_length=1, description="Password reset token")
    new_password: str = Field(
        ..., min_length=8, max_length=100, description="New password"
    )
    confirm_new_password: str = Field(
        ..., min_length=8, max_length=100, description="New password confirmation"
    )

    @field_validator("new_password")
    @classmethod
    def validate_new_password_strength(cls, v: str) -> str:
        """Validate new password meets security requirements."""
        if len(v) < 8:
            raise ValueError("New password must be at least 8 characters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("New password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("New password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("New password must contain at least one digit")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError("New password must contain at least one special character")
        return v

    @model_validator(mode="after")
    def validate_passwords_match(self) -> "ResetPasswordRequest":
        """Validate that new_password and confirm_new_password match."""
        if (
            self.new_password
            and self.confirm_new_password
            and self.new_password != self.confirm_new_password
        ):
            raise ValueError("Passwords do not match")
        return self


# Response Schemas
class UserResponse(UserBase):
    """User response schema."""

    id: int = Field(..., description="User ID")
    is_active: bool = Field(..., description="User active status")
    max_session: int = Field(
        ..., ge=1, le=10, description="Maximum concurrent sessions"
    )
    # sessions: List[str] = Field(..., description="Active session IDs")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    created_at: datetime = Field(..., description="User creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")


class UserWithRolesResponse(UserResponse):
    """User response with roles information."""

    roles: List[Dict[str, Any]] = Field(
        ..., description="User roles with resource context"
    )


class TokenData(TokenBase):
    """Token data response schema."""

    access_token: str = Field(..., description="Access token")
    refresh_token: str = Field(..., description="Refresh token")
    expires_in: Optional[int] = Field(None, description="Token expiration in seconds")


class AuthResponse(BaseModel):
    """Authentication response schema."""

    user: UserResponse = Field(..., description="User information")
    tokens: TokenData = Field(..., description="Authentication tokens")


class MessageResponse(BaseModel):
    """Generic message response schema."""

    message: str = Field(..., description="Response message")
    success: Optional[bool] = Field(True, description="Operation success status")


class UserListResponse(BaseModel):
    """Response model for user list."""

    users: List[UserResponse] = Field(..., description="List of users")
    total: int = Field(..., ge=0, description="Total number of users")


class UserPaginatedResponse(BaseModel):
    """Response model for paginated users."""

    users: List[UserResponse] = Field(..., description="List of users")
    pagination: Dict[str, Any] = Field(..., description="Pagination metadata")


class AdminStatsResponse(BaseModel):
    """Response model for admin statistics."""

    total_users: int = Field(..., ge=0, description="Total number of users")
    active_users: int = Field(..., ge=0, description="Number of active users")
    admin_users: int = Field(..., ge=0, description="Number of admin users")
    recent_signups: List[UserResponse] = Field(
        ..., description="Recently registered users"
    )
    user_growth: Dict[str, int] = Field(..., description="User growth statistics")


class PermissionCreate(BaseModel):
    """Permission creation validator."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=100, description="Permission name")
    code: str = Field(..., min_length=1, max_length=100, description="Permission code")
    description: Optional[str] = Field(
        None, max_length=500, description="Permission description"
    )

    @field_validator("code")
    @classmethod
    def validate_permission_code(cls, v: str) -> str:
        """Validate permission code format."""
        if not re.match(r"^[a-z_]+\.[a-z_]+$", v):
            raise ValueError(
                "Permission code must be in format: domain.action (e.g., product.create)"
            )
        return v


class PermissionUpdate(BaseModel):
    """Permission update validator."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Permission name"
    )
    code: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Permission code"
    )
    description: Optional[str] = Field(
        None, max_length=500, description="Permission description"
    )

    @field_validator("code")
    @classmethod
    def validate_permission_code(cls, v: Optional[str]) -> Optional[str]:
        """Validate permission code format."""
        if v and not re.match(r"^[a-z_]+\.[a-z_]+$", v):
            raise ValueError(
                "Permission code must be in format: domain.action (e.g., product.create)"
            )
        return v


class RoleCreate(BaseModel):
    """Role creation validator."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=50, description="Role name")
    description: Optional[str] = Field(
        None, max_length=500, description="Role description"
    )

    @field_validator("name")
    @classmethod
    def validate_role_name(cls, v: str) -> str:
        """Validate role name format."""
        if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", v):
            raise ValueError(
                "Role name can only contain letters, numbers, and underscores"
            )
        return v


class RoleUpdate(BaseModel):
    """Role update validator."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: Optional[str] = Field(
        None, min_length=1, max_length=50, description="Role name"
    )
    description: Optional[str] = Field(
        None, max_length=500, description="Role description"
    )

    @field_validator("name")
    @classmethod
    def validate_role_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate role name format."""
        if v and not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", v):
            raise ValueError(
                "Role name can only contain letters, numbers, and underscores"
            )
        return v


# NEW SCHEMAS BASED ON DATABASE TABLES
class UserRoleCreate(BaseModel):
    """User-Role assignment schema."""

    user_id: int = Field(..., gt=0, description="User ID")
    role_id: int = Field(..., gt=0, description="Role ID")
    resource_id: Optional[int] = Field(
        None, gt=0, description="Resource ID for scoped role"
    )


class UserRoleUpdate(BaseModel):
    """User-Role update schema."""

    resource_id: Optional[int] = Field(
        None, gt=0, description="Resource ID for scoped role"
    )


class RolePermissionCreate(BaseModel):
    """Role-Permission assignment schema."""

    role_id: int = Field(..., gt=0, description="Role ID")
    permission_id: int = Field(..., gt=0, description="Permission ID")


class RolePermissionResponse(BaseModel):
    """Role-Permission response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Association ID")
    role_id: int = Field(..., description="Role ID")
    permission_id: int = Field(..., description="Permission ID")
    created_at: datetime = Field(..., description="Creation timestamp")


class UserRoleResponse(BaseModel):
    """User-Role response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Association ID")
    user_id: int = Field(..., description="User ID")
    role_id: int = Field(..., description="Role ID")
    resource_id: Optional[int] = Field(None, description="Resource ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    user: Optional[UserResponse] = Field(None, description="User details")
    role: Optional[Dict[str, Any]] = Field(None, description="Role details")
    resource: Optional[Dict[str, Any]] = Field(None, description="Resource details")


class PermissionResponse(BaseModel):
    """Permission response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Permission ID")
    name: str = Field(..., description="Permission name")
    code: str = Field(..., description="Permission code")
    description: Optional[str] = Field(None, description="Permission description")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")


class RoleResponse(BaseModel):
    """Role response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Role ID")
    name: str = Field(..., description="Role name")
    description: Optional[str] = Field(None, description="Role description")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")
    permissions: List[PermissionResponse] = Field([], description="Role permissions")


class RoleWithPermissionsResponse(RoleResponse):
    """Role response with detailed permissions."""

    permissions: List[PermissionResponse] = Field(..., description="Role permissions")
    user_count: int = Field(0, description="Number of users with this role")


class ResourceCreate(BaseModel):
    """Resource creation schema."""

    model_config = ConfigDict(str_strip_whitespace=True)

    type: str = Field(..., min_length=1, max_length=50, description="Resource type")
    identifier: str = Field(
        ..., min_length=1, max_length=100, description="Resource identifier"
    )
    name: str = Field(..., min_length=1, max_length=100, description="Resource name")
    description: Optional[str] = Field(None, description="Resource description")
    is_active: bool = Field(True, description="Resource active status")

    @field_validator("type", "identifier")
    @classmethod
    def validate_resource_identifiers(cls, v: str) -> str:
        """Validate resource type and identifier format."""
        if not re.match(r"^[a-z_][a-z0-9_]*$", v):
            raise ValueError(
                "Resource type and identifier can only contain lowercase letters, numbers, and underscores"
            )
        return v


class ResourceUpdate(BaseModel):
    """Resource update schema."""

    model_config = ConfigDict(str_strip_whitespace=True)

    type: Optional[str] = Field(
        None, min_length=1, max_length=50, description="Resource type"
    )
    identifier: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Resource identifier"
    )
    name: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Resource name"
    )
    description: Optional[str] = Field(None, description="Resource description")
    is_active: Optional[bool] = Field(None, description="Resource active status")

    @field_validator("type", "identifier")
    @classmethod
    def validate_resource_identifiers(cls, v: Optional[str]) -> Optional[str]:
        """Validate resource type and identifier format."""
        if v and not re.match(r"^[a-z_][a-z0-9_]*$", v):
            raise ValueError(
                "Resource type and identifier can only contain lowercase letters, numbers, and underscores"
            )
        return v


class ResourceResponse(BaseModel):
    """Resource response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Resource ID")
    type: str = Field(..., description="Resource type")
    identifier: str = Field(..., description="Resource identifier")
    name: str = Field(..., description="Resource name")
    description: Optional[str] = Field(None, description="Resource description")
    is_active: bool = Field(..., description="Resource active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Update timestamp")


class PermissionCheckRequest(BaseModel):
    """Permission check request schema."""

    permission_code: str = Field(..., description="Permission code to check")
    resource_type: Optional[str] = Field(None, description="Resource type")
    resource_identifier: Optional[str] = Field(None, description="Resource identifier")


class PermissionCheckResponse(BaseModel):
    """Permission check response schema."""

    has_permission: bool = Field(..., description="Permission check result")
    user_id: int = Field(..., description="User ID")
    permission_code: str = Field(..., description="Permission code checked")
    resource_type: Optional[str] = Field(None, description="Resource type")
    resource_identifier: Optional[str] = Field(None, description="Resource identifier")


class UserPermissionsResponse(BaseModel):
    """User permissions response schema."""

    user_id: int = Field(..., description="User ID")
    permissions: List[str] = Field(..., description="List of permission codes")
    accessible_resources: Dict[str, List[Dict[str, Any]]] = Field(
        ..., description="Accessible resources by type"
    )
