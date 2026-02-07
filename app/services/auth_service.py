"""Auth business logic."""

from datetime import timedelta
from app.api.v1.auth.schemas import (
    ForgotPasswordResponse,
    LoginResponse,
    ResetPasswordResponse,
    UserRegisterRequest,
    VerifyEmailResponse,
)
from app.common.enums import UserStatus
from app.core.config import get_settings
from app.core.exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.core.security import (
    create_access_token,
    create_email_verification_token,
    create_reset_password_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.repositories.user_repository import UserRepository
from app.repositories.user_sessions_repository import UserSessionsRepository
from app.services.email_service import EmailService
from app.services.user_sessions_service import UserSessionsService
from app.utils.datetime import utc_now
from app.utils.validators import normalize_email
from app.models.user import User


class AuthService:
    """Authentication service."""

    def __init__(
        self, user_repo: UserRepository, user_sessions_repo: UserSessionsRepository
    ):
        self.user_repo = user_repo
        self.user_sessions_service = UserSessionsService(user_sessions_repo)
        self.email_service = EmailService()
        self.settings = get_settings()

    def login(
        self, email: str, password: str, ip_address: str, user_agent: str
    ) -> LoginResponse:
        """Login with email and password. Returns access token.

        Args:
            email: User email
            password: User password
            ip_address: User IP address
            user_agent: User user agent

        Returns:
            LoginResponse: Login response

        Raises:
            UnauthorizedError: Invalid email or password
            ForbiddenError: Account is inactive
        """

        # normalize email remove whitespace and convert to lowercase
        email = normalize_email(email)

        # get user by email
        user = self.user_repo.get_by_email(email)

        # check if user exists and password is correct
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")

        # check if user is active
        if not user.is_active:
            raise ForbiddenError("Account is inactive")

        # create access token
        access_token = create_access_token(subject=user.id)

        # update user with the access token
        user.access_token = access_token

        # create user session
        self.user_sessions_service.create_session(
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
            access_token=access_token,
            expires_at=utc_now()
            + timedelta(minutes=self.settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            created_by=user.id,
        )

        # return login response
        return LoginResponse.model_validate(user)

    def register(self, data: UserRegisterRequest) -> User:
        """Register new user.

        Args:
            data: User register request data

        Returns:
            User: Registered user

        Raises:
            ConflictError: Email already registered
        """

        # normalize email remove whitespace and convert to lowercase
        email = normalize_email(data.email)

        # check if email is already registered
        if self.user_repo.get_by_email(email, exclude_id=None):
            raise ConflictError("Email already registered")

        # create user
        user = User(
            email=email,
            hashed_password=get_password_hash(data.password),
            full_name=data.full_name.strip(),
            is_active=True,
        )
        user = self.user_repo.create(user)

        # create email verification token
        verification_token = create_email_verification_token(user.id)

        # create verification link
        verification_link = (
            f"{self.settings.FRONTEND_URL}/verify-email?token={verification_token}"
        )

        # update user with the verification token and status
        updated_user = self.user_repo.update(
            {"id": user.id},
            {
                "email_verification_token": verification_token,
                "status": UserStatus.PENDING,
            },
        )

        # send welcome email
        self.email_service.send_welcome(
            updated_user.email, updated_user.full_name, verification_link
        )

        return updated_user

    def verify_email(self, token: str) -> VerifyEmailResponse:
        """Verify email and return access token.

        Args:
            token: Email verification token

        Returns:
            VerifyEmailResponse: Verify email response

        Raises:
            UnauthorizedError: Invalid verification token
            NotFoundError: User not found
            ForbiddenError: Email already verified
        """

        # decode token and check if it is a email verification token
        payload = decode_token(token)

        # check if the token is a email verification token
        if not payload or payload.get("type") != "email_verification":
            raise UnauthorizedError("Invalid verification token")

        # get user by id
        user_id = payload.get("sub")
        user = self.user_repo.get(user_id)

        # check if user exists
        if not user:
            raise UnauthorizedError("User not found")

        # check if user is pending verification
        if user.status != UserStatus.PENDING:
            raise ForbiddenError("Email already verified")

        # update user with the verification token and status
        user.email_verified_at = utc_now()
        user.status = UserStatus.ACTIVE
        user.email_verification_token = None

        self.user_repo.update(
            {"id": user.id},
            {
                "email_verified_at": utc_now(),
                "status": UserStatus.ACTIVE,
                "email_verification_token": None,
            },
        )

        # return response
        return VerifyEmailResponse(email=user.email, is_verified=True)

    def forgot_password(self, email: str) -> ForgotPasswordResponse:
        """Forgot password and send reset password email.

        Args:
            email: User email

        Returns:
            ForgotPasswordResponse: Forgot password response

        Raises:
            NotFoundError: User not found
            ForbiddenError: Account is inactive
        """

        # normalize email remove whitespace and convert to lowercase
        email = normalize_email(email)

        # get user by email
        user = self.user_repo.get_by_email(email)

        # check if user exists
        if not user:
            raise NotFoundError("User not found")

        # check if user is active
        if not user.is_active:
            raise ForbiddenError("Account is inactive")

        # create reset password token
        reset_password_token = create_reset_password_token(user.id)

        # create reset password link
        reset_password_link = (
            f"{self.settings.FRONTEND_URL}/reset-password?token={reset_password_token}"
        )

        # update user with the reset password token
        self.user_repo.update(
            {"id": user.id}, {"reset_password_token": reset_password_token}
        )

        # send reset password email
        self.email_service.send_reset_password(
            user.email, user.full_name, reset_password_link
        )

        # return response
        return ForgotPasswordResponse(
            email=user.email,
        )

    def reset_password(self, token: str, password: str) -> ResetPasswordResponse:
        """Reset password and return access token.

        Args:
            token: Reset password token
            password: New password

        Returns:
            ResetPasswordResponse: Reset password response

        Raises:
            UnauthorizedError: Invalid reset password token
            NotFoundError: User not found
            ForbiddenError: Account is inactive
        """

        # decode token and check if it is a reset password token
        payload = decode_token(token)

        # check if the token is a reset password token
        if not payload or payload.get("type") != "reset_password":
            raise UnauthorizedError("Invalid reset password token")

        # get user by id
        user_id = payload.get("sub")
        user = self.user_repo.get(user_id)

        # check if user exists
        if not user:
            raise NotFoundError("User not found")

        # check if user is active
        if not user.is_active:
            raise ForbiddenError("Account is inactive")

        # update user with the new password
        self.user_repo.update(
            {"id": user.id},
            {
                "hashed_password": get_password_hash(password),
                # "reset_password_token": None,
            },
        )

        # delete all user sessions
        self.user_sessions_service.delete_all_sessions(user.id)

        # return response
        return ResetPasswordResponse(email=user.email, is_reset=True)
