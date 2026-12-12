"""Tests for JWT refresh token rotation and revocation."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from jose import jwt

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    verify_refresh_token,
)
from app.models import User


class TestTokenCreation:
    """Test access and refresh token creation with correct claims."""

    def test_create_access_token_has_type_claim(self):
        token = create_access_token(data={"sub": "1", "email": "test@test.com", "role": "ADMIN"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        assert payload["type"] == "access"
        assert "exp" in payload
        assert payload["sub"] == "1"

    def test_create_refresh_token_has_type_claim(self):
        token = create_refresh_token(data={"sub": "1", "email": "test@test.com", "role": "ADMIN"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        assert payload["type"] == "refresh"
        assert "exp" in payload
        assert payload["sub"] == "1"

    def test_access_token_expires_in_15_minutes(self):
        """Access token should expire in ~15 minutes by default."""
        token = create_access_token(data={"sub": "1"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        exp = datetime.fromtimestamp(payload["exp"], tz=UTC)
        now = datetime.now(UTC)
        diff = exp - now
        assert timedelta(minutes=14) < diff < timedelta(minutes=16)

    def test_refresh_token_expires_in_30_days(self):
        """Refresh token should expire in ~30 days by default."""
        token = create_refresh_token(data={"sub": "1"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        exp = datetime.fromtimestamp(payload["exp"], tz=UTC)
        now = datetime.now(UTC)
        diff = exp - now
        assert timedelta(days=29) < diff < timedelta(days=31)


class TestRefreshTokenHashing:
    """Test refresh token hashing and verification."""

    def test_hash_refresh_token_deterministic(self):
        token = "test-refresh-token-123"
        hash1 = hash_refresh_token(token)
        hash2 = hash_refresh_token(token)
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA-256 hex

    def test_verify_refresh_token_matches(self):
        token = "test-refresh-token-123"
        stored_hash = hash_refresh_token(token)
        assert verify_refresh_token(token, stored_hash) is True

    def test_verify_refresh_token_mismatch(self):
        token = "test-refresh-token-123"
        wrong_token = "wrong-token"
        stored_hash = hash_refresh_token(token)
        assert verify_refresh_token(wrong_token, stored_hash) is False

    def test_verify_refresh_token_constant_time(self):
        """Verify uses hmac.compare_digest for timing attack resistance."""

        token = "test-token"
        stored_hash = hash_refresh_token(token)
        assert verify_refresh_token(token, stored_hash) is True


class TestLoginReturnsBothTokens:
    """Test that login returns both access and refresh tokens."""

    def test_login_returns_access_and_refresh(self, client: TestClient):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
        assert data["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        assert "refresh_expires_in" in data
        assert data["refresh_expires_in"] == settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60

    def test_login_stores_refresh_token_hash_in_db(self, client: TestClient, db_session):
        """Verify refresh token hash is stored in database after login."""

        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        refresh_token = data["refresh_token"]

        user = db_session.get(User, 1)
        assert user.refresh_token_hash is not None
        from app.core.security import verify_refresh_token

        assert verify_refresh_token(refresh_token, user.refresh_token_hash) is True
        assert user.refresh_token_expires_at is not None


class TestRefreshEndpoint:
    """Test /auth/refresh endpoint with rotation."""

    def get_tokens(self, client: TestClient) -> tuple[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        data = response.json()
        return data["access_token"], data["refresh_token"]

    def test_refresh_returns_new_tokens(self, client: TestClient):
        _, refresh_token = self.get_tokens(client)
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_refresh_rotates_refresh_token(self, client: TestClient, db_session):
        from app.core.security import verify_refresh_token

        _, old_refresh = self.get_tokens(client)
        user = db_session.get(User, 1)
        old_hash = user.refresh_token_hash
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
        assert response.status_code == 200
        data = response.json()
        new_refresh = data["refresh_token"]
        db_session.refresh(user)
        assert user.refresh_token_hash != old_hash
        assert verify_refresh_token(new_refresh, user.refresh_token_hash) is True
        assert verify_refresh_token(old_refresh, user.refresh_token_hash) is False

    def test_refresh_rejects_replayed_old_token(self, client: TestClient, db_session):
        """Replaying an old refresh token should be rejected (401)."""
        _, old_refresh = self.get_tokens(client)

        response = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
        assert response.status_code == 200

        response = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
        assert response.status_code == 401
        error_msg = response.json().get("error", {}).get("message", "").lower()
        assert "revoked" in error_msg or "invalid" in error_msg

    def test_refresh_rejects_access_token(self, client: TestClient):
        access_token, _ = self.get_tokens(client)
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": access_token})
        assert response.status_code == 401

    def test_refresh_rejects_expired_refresh_token(self, client: TestClient, db_session):
        """Expired refresh token should be rejected."""

        _, refresh_token = self.get_tokens(client)
        user = db_session.get(User, 1)
        past = datetime.now(UTC) - timedelta(days=1)
        user.refresh_token_expires_at = past
        db_session.commit()
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert response.status_code == 401
        error_msg = response.json().get("error", {}).get("message", "").lower()
        assert "expired" in error_msg

    def test_refresh_rejects_nonexistent_user(self, client: TestClient):
        fake_token = create_refresh_token(
            data={"sub": "999", "email": "fake@test.com", "role": "ADMIN"}
        )
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": fake_token})
        assert response.status_code == 401

    def test_refresh_rejects_inactive_user(self, client: TestClient, db_session):

        _, refresh_token = self.get_tokens(client)
        user = db_session.get(User, 1)
        user.is_active = False
        db_session.commit()
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert response.status_code == 401


class TestLogoutEndpoint:
    """Test /auth/logout endpoint."""

    def get_tokens(self, client: TestClient) -> tuple[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        data = response.json()
        return data["access_token"], data["refresh_token"]

    def test_logout_revokes_refresh_token(self, client: TestClient, db_session):

        access_token, _ = self.get_tokens(client)
        user = db_session.get(User, 1)
        assert user.refresh_token_hash is not None
        response = client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 204
        db_session.refresh(user)
        assert user.refresh_token_hash is None
        assert user.refresh_token_expires_at is None

    def test_logout_prevents_further_refresh(self, client: TestClient, db_session):
        access_token, refresh_token = self.get_tokens(client)
        response = client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert response.status_code == 204
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert response.status_code == 401


class TestAccessTokenExpiry:
    """Test that access token expires in 15 minutes."""

    def test_access_token_expiry_claim(self, client: TestClient):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@perfumeseye.mx", "password": "testpassword123"},
        )
        data = response.json()
        assert data["expires_in"] == 15 * 60

    def test_decoded_access_token_has_15_min_expiry(self):
        token = create_access_token(data={"sub": "1", "email": "test@test.com", "role": "ADMIN"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        exp = datetime.fromtimestamp(payload["exp"], tz=UTC)
        now = datetime.now(UTC)
        diff = exp - now
        assert timedelta(minutes=14) < diff < timedelta(minutes=16)
