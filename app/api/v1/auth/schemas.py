"""Auth API schemas (re-export)."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.common.enums import UserStatus


class LoginRequest(BaseModel):
    """Login request body."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class UserRegisterRequest(LoginRequest):
    """User register request body. Extends LoginRequest."""

    full_name: str = Field(..., min_length=1)


class UserRegisterResponse(BaseModel):
    """User register response body."""

    id: str = Field(..., description="User ID")
    email: EmailStr = Field(..., description="User email")
    full_name: str = Field(..., description="User full name")
    is_active: bool = Field(..., description="User is active")
    status: UserStatus = Field(..., description="User status")

    model_config = ConfigDict(from_attributes=True)


class VerifyEmailRequest(BaseModel):
    """Verify email request body."""

    token: str = Field(..., description="Verification token")

    model_config = ConfigDict(from_attributes=True)


class VerifyEmailResponse(BaseModel):
    """Verify email response body."""

    email: EmailStr = Field(..., description="User email")
    is_verified: bool = Field(..., description="User is verified")

    model_config = ConfigDict(from_attributes=True)


class LoginResponse(BaseModel):
    """Login response body."""

    id: str = Field(..., description="User ID")
    email: EmailStr = Field(..., description="User email")
    full_name: str = Field(..., description="User full name")
    is_active: bool = Field(..., description="User is active")
    access_token: str = Field(..., description="Access token")
    status: UserStatus = Field(..., description="User status")

    model_config = ConfigDict(from_attributes=True)


class ForgotPasswordRequest(BaseModel):
    """Forgot password request body."""

    email: EmailStr = Field(..., description="User email")

    model_config = ConfigDict(from_attributes=True)


class ForgotPasswordResponse(BaseModel):
    """Forgot password response body."""

    email: EmailStr = Field(..., description="User email")


class ResetPasswordRequest(BaseModel):
    """Reset password request body."""

    token: str = Field(..., description="Reset password token")
    password: str = Field(..., description="New password")

    model_config = ConfigDict(from_attributes=True)


class ResetPasswordResponse(BaseModel):
    """Reset password response body."""

    email: EmailStr = Field(..., description="User email")
    is_reset: bool = Field(..., description="Password reset status")

    model_config = ConfigDict(from_attributes=True)


class CreateUserSessionSchema(BaseModel):
    """Create user session schema."""

    user_id: str = Field(..., description="User ID")
    ip_address: str = Field(..., description="IP address")
    user_agent: str = Field(..., description="User agent")
    access_token: str = Field(..., description="Access token")
    expires_at: datetime = Field(..., description="Expires at")

    model_config = ConfigDict(from_attributes=True)
