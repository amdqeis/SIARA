from __future__ import annotations

from datetime import UTC, datetime

from jwt import ExpiredSignatureError, InvalidTokenError
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token, decode_access_token, verify_password
from app.models.revoked_tokens import RevokedToken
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

    async def logout(self, token: str) -> None:
        try:
            payload = decode_access_token(token)
        except ExpiredSignatureError as exc:
            raise UnauthorizedError("Token autentikasi sudah kedaluwarsa.") from exc
        except InvalidTokenError as exc:
            raise UnauthorizedError("Token autentikasi tidak valid.") from exc

        subject = payload.get("sub")
        token_jti = payload.get("jti")
        expires_at = payload.get("exp")
        if not subject or not token_jti or expires_at is None:
            raise UnauthorizedError("Token autentikasi tidak valid.")

        if isinstance(expires_at, (int, float)):
            expires_at_dt = datetime.fromtimestamp(expires_at, tz=UTC)
        elif isinstance(expires_at, datetime):
            expires_at_dt = expires_at
        else:
            raise UnauthorizedError("Token autentikasi tidak valid.")

        self.repository.session.add(
            RevokedToken(
                token_jti=str(token_jti),
                user_id=int(str(subject)),
                expires_at=expires_at_dt,
            )
        )
        try:
            await self.repository.session.commit()
        except IntegrityError:
            await self.repository.session.rollback()

    @staticmethod
    def to_authenticated_user(user: object) -> AuthenticatedUser:
        return AuthenticatedUser(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
        )
