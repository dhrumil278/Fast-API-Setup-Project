"""Auth API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.v1.auth.dependencies import get_auth_service, get_client_ip, get_user_agent
from app.api.v1.auth.schemas import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    LoginResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
    UserRegisterRequest,
    UserRegisterResponse,
    VerifyEmailRequest,
    VerifyEmailResponse,
)
from app.common.responses import success_response
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=dict)
def login(
    body: LoginRequest,
    ip_address: Annotated[str, Depends(get_client_ip)],
    user_agent: Annotated[str, Depends(get_user_agent)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """Login with email and password. Returns access token."""
    response = auth_service.login(body.email, body.password, ip_address, user_agent)
    return success_response(
        data=LoginResponse.model_validate(response), message="Login successful"
    )


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register(
    body: UserRegisterRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """Register a new user and send welcome email."""
    user = auth_service.register(body)
    return success_response(
        data=UserRegisterResponse.model_validate(user),
        message="Registration successful",
    )


@router.post("/verify-email", response_model=dict)
def verify_email(
    body: VerifyEmailRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """Verify email and return access token."""
    response = auth_service.verify_email(body.token)
    return success_response(
        data=VerifyEmailResponse.model_validate(response), message="Email verified"
    )


@router.post("/forgot-password", response_model=dict)
def forgot_password(
    body: ForgotPasswordRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """Forgot password and send reset password email."""
    response = auth_service.forgot_password(body.email)
    return success_response(
        data=ForgotPasswordResponse.model_validate(response),
        message="Reset password email sent successfully",
    )


@router.post("/reset-password", response_model=dict)
def reset_password(
    body: ResetPasswordRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    """Reset password and return access token."""
    response = auth_service.reset_password(body.token, body.password)
    return success_response(
        data=ResetPasswordResponse.model_validate(response),
        message="Password reset successfully",
    )
