from __future__ import annotations

import pytest

from app.core.constants import UserRole
from app.models.users import User
from app.services.auth import AuthService


class FakeSession:
    def __init__(self) -> None:
        self.commit_calls = 0

    async def commit(self) -> None:
        self.commit_calls += 1


class FakeRepository:
    def __init__(self, user: User) -> None:
        self.session = FakeSession()
        self._user = user

    async def get_user_by_email(self, email: str) -> User | None:
        return self._user if email.lower() == self._user.email.lower() else None


@pytest.mark.anyio
async def test_login_upgrades_legacy_plaintext_password_hash(monkeypatch: pytest.MonkeyPatch) -> None:
    user = User(
        id=1,
        name="Siswa",
        email="siswa@example.com",
        password_hash="123123",
        role=UserRole.STUDENT,
        is_active=True,
    )
    repository = FakeRepository(user)
    service = AuthService(repository)  # type: ignore[arg-type]

    monkeypatch.setattr("app.services.auth.create_access_token", lambda *args, **kwargs: "token")

    result = await service.login("siswa@example.com", "123123")

    assert result.access_token == "token"
    assert user.password_hash != "123123"
    assert user.password_hash.startswith("$2")
    assert repository.session.commit_calls == 1
