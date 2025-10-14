"""
Authentication endpoints for user registration, login, and token management
"""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, get_current_verified_user
from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.crud import email_verification_token as verification_token_crud
from app.crud import password_reset_token as reset_token_crud
from app.crud import user as user_crud
from app.models.user import User
from app.schemas.user import (
    EmailVerification,
    Message,
    MessageWithEmail,
    PasswordChange,
    PasswordReset,
    PasswordResetRequest,
    RefreshToken,
    Token,
    TokenWithUser,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.email import (
    send_password_changed_email,
    send_password_reset_email,
    send_verification_email,
    send_welcome_email,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ============================================
# REGISTRATION
# ============================================


@router.post(
    "/register",
    response_model=MessageWithEmail,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_data: UserRegister,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user

    - Creates user account
    - Sends verification email
    - Returns success message
    """
    # Check if user already exists
    existing_user = await user_crud.get_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create user
    user = await user_crud.create(
        db=db,
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name,
        phone=user_data.phone,
        currency=user_data.currency,
        timezone=user_data.timezone,
    )

    # In development, automatically verify the user
    if settings.should_skip_email_verification:
        await user_crud.update(db=db, user=user, is_verified=True)
        return MessageWithEmail(
            message="Registration successful. Account automatically verified in development mode.",
            email=user.email,
        )
    else:
        # Create verification token
        verification_token = await verification_token_crud.create(db=db, user_id=user.id)

        # Send verification email in background
        background_tasks.add_task(
            send_verification_email,
            to_email=user.email,
            full_name=user.full_name,
            verification_token=verification_token.token,
        )

        return MessageWithEmail(
            message=("Registration successful. " "Please check your email to verify your account."),
            email=user.email,
        )


# ============================================
# LOGIN
# ============================================


@router.post("/login", response_model=TokenWithUser)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """
    Login with email and password

    - Authenticates user
    - Returns access and refresh tokens with user data
    """
    # Authenticate user
    user = await user_crud.authenticate(
        db=db, email=credentials.email, password=credentials.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    # Create tokens
    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)

    return TokenWithUser(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


# ============================================
# TOKEN REFRESH
# ============================================


@router.post("/refresh", response_model=Token)
async def refresh_access_token(
    refresh_data: RefreshToken,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh access token using refresh token

    - Validates refresh token
    - Returns new access and refresh tokens
    """
    # Verify refresh token
    user_id = verify_token(refresh_data.refresh_token, token_type="refresh")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user
    user = await user_crud.get_by_id(db, user_id)

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create new tokens
    access_token = create_access_token(subject=user.id)
    new_refresh_token = create_refresh_token(subject=user.id)

    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


# ============================================
# EMAIL VERIFICATION
# ============================================


@router.post("/verify-email", response_model=Message)
async def verify_email(
    verification: EmailVerification,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Verify user email with token

    - Validates verification token
    - Marks user as verified
    - Sends welcome email
    """
    # Get and validate token
    token = await verification_token_crud.get_valid_token(
        db=db, token=verification.token
    )

    if not token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token",
        )

    # Get user
    user = await user_crud.get_by_id(db, token.user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Check if already verified
    if user.is_verified:
        return Message(message="Email already verified")

    # Mark token as verified
    await verification_token_crud.mark_as_verified(db, token)

    # Mark user as verified
    await user_crud.verify_email(db, user)

    # Revoke all other verification tokens for this user
    await verification_token_crud.revoke_all_for_user(db, user.id)

    # Send welcome email in background
    background_tasks.add_task(
        send_welcome_email,
        to_email=user.email,
        full_name=user.full_name,
    )

    return Message(message="Email verified successfully")


@router.post("/resend-verification", response_model=MessageWithEmail)
async def resend_verification(
    email_data: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Resend verification email

    - Creates new verification token
    - Sends verification email
    """
    # Get user
    user = await user_crud.get_by_email(db, email_data.email)

    if not user:
        # Don't reveal if user exists
        return MessageWithEmail(
            message="If the email exists, a verification email has been sent.",
            email=email_data.email,
        )

    # Check if already verified
    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified",
        )

    # Check if there's a pending verification
    has_pending = await verification_token_crud.has_pending_verification(db, user.id)

    if has_pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification email already sent. Please check your inbox.",
        )

    # Create new verification token
    verification_token = await verification_token_crud.create(db=db, user_id=user.id)

    # Send verification email in background
    background_tasks.add_task(
        send_verification_email,
        to_email=user.email,
        full_name=user.full_name,
        verification_token=verification_token.token,
    )

    return MessageWithEmail(
        message="Verification email sent. Please check your inbox.",
        email=user.email,
    )


# ============================================
# PASSWORD RESET
# ============================================


@router.post("/request-password-reset", response_model=Message)
async def request_password_reset(
    reset_request: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Request password reset

    - Creates password reset token
    - Sends password reset email
    """
    # Get user
    user = await user_crud.get_by_email(db, reset_request.email)

    # Don't reveal if user exists (security best practice)
    if not user:
        return Message(
            message="If the email exists, a password reset link has been sent."
        )

    # Create password reset token
    reset_token = await reset_token_crud.create(db=db, user_id=user.id)

    # Send password reset email in background
    background_tasks.add_task(
        send_password_reset_email,
        to_email=user.email,
        full_name=user.full_name,
        reset_token=reset_token.token,
    )

    return Message(message="If the email exists, a password reset link has been sent.")


@router.post("/reset-password", response_model=Message)
async def reset_password(
    reset_data: PasswordReset,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Reset password with token

    - Validates reset token
    - Updates user password
    - Revokes all reset tokens
    - Sends confirmation email
    """
    # Get and validate token
    token = await reset_token_crud.get_valid_token(db=db, token=reset_data.token)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token",
        )

    # Get user
    user = await user_crud.get_by_id(db, token.user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Update password
    await user_crud.update_password(db, user, reset_data.new_password)

    # Mark token as used
    await reset_token_crud.mark_as_used(db, token)

    # Revoke all other reset tokens for this user
    await reset_token_crud.revoke_all_for_user(db, user.id)

    # Send password changed email in background
    background_tasks.add_task(
        send_password_changed_email,
        to_email=user.email,
        full_name=user.full_name,
    )

    return Message(message="Password reset successfully")


# ============================================
# CHANGE PASSWORD
# ============================================


@router.post("/change-password", response_model=Message)
async def change_password(
    password_data: PasswordChange,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Change password for authenticated user

    - Requires current password
    - Updates to new password
    - Sends confirmation email
    """
    # Verify current password
    user = await user_crud.authenticate(
        db=db,
        email=current_user.email,
        password=password_data.current_password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    # Update password
    await user_crud.update_password(db, user, password_data.new_password)

    # Send password changed email in background
    background_tasks.add_task(
        send_password_changed_email,
        to_email=user.email,
        full_name=user.full_name,
    )

    return Message(message="Password changed successfully")


# ============================================
# GET CURRENT USER
# ============================================


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """
    Get current authenticated user

    - Returns user profile information
    """
    return current_user


# ============================================
# LOGOUT (optional - client-side token removal)
# ============================================


@router.post("/logout", response_model=Message)
async def logout():
    """
    Logout user

    Note: JWT tokens are stateless, so logout is handled client-side
    by removing the token from storage.

    This endpoint exists for consistency and future token blacklisting.
    """
    return Message(message="Logged out successfully. Please remove tokens from client.")
