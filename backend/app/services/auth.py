from __future__ import annotations

from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token, verify_password
from app.repositories.auth import AuthRepository
from app.schemas.auth import AuthenticatedUser, TokenResponse


class AuthService:
    def __init__(self, repository: AuthRepository) -> None:
        self.repository = repository

    async def login(self, email: str, password: str) -> TokenResponse:
        user = await self.repository.get_user_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Email atau password tidak valid.")
        if not user.is_active:
            raise UnauthorizedError("User tidak aktif.")

        token = create_access_token(str(user.id), extra_claims={"role": user.role.value})
        return TokenResponse(access_token=token)

    @staticmethod
    def to_authenticated_user(user: object) -> AuthenticatedUser:
        return AuthenticatedUser(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
        )
