"""
Authentication API endpoints.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.core.database import get_db
from src.models.user import User
from src.repositories.organization_repository import OrganizationRepository
from src.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
)
from src.schemas.organization import OrganizationWithRoleResponse
from src.schemas.user import UserResponse
from src.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Register new user and create organization. User becomes owner of the organization.",
)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Register new user and create organization."""
    auth_service = AuthService(db)

    user, organization, access_token, refresh_token = await auth_service.register(
        email=request.email,
        password=request.password,
        name=request.name,
        organization_name=request.organization_name,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login",
    description="Authenticate user and get access tokens.",
)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Login and get access tokens."""
    auth_service = AuthService(db)

    user, access_token, refresh_token = await auth_service.login(
        email=request.email,
        password=request.password,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Get new access token using refresh token.",
)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Refresh access token."""
    auth_service = AuthService(db)

    access_token = await auth_service.refresh_access_token(request.refresh_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=request.refresh_token,  # Return same refresh token
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get current authenticated user information.",
)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Get current user information."""
    return UserResponse.model_validate(current_user)


@router.get(
    "/me/organizations",
    response_model=list[OrganizationWithRoleResponse],
    summary="Get user organizations",
    description="Get all organizations where current user is a member.",
)
async def get_my_organizations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[OrganizationWithRoleResponse]:
    """Get user organizations with roles."""
    org_repo = OrganizationRepository(db)
    organizations = await org_repo.get_user_organizations(current_user.id)

    result = []
    for org in organizations:
        role = await org_repo.get_member_role(org.id, current_user.id)
        result.append(
            OrganizationWithRoleResponse(
                id=org.id,
                name=org.name,
                role=role,
                created_at=org.created_at,
            )
        )

    return result

