import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.hash import argon2
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models import User, UserRole

# JWT Configuration
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS

# OAuth2 scheme for token extraction (with auto_error=False for optional auth)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)
oauth2_scheme_required = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


class TokenData(BaseModel):
    user_id: int | None = None
    email: str | None = None
    role: str | None = None
    token_type: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


def get_password_hash(password: str) -> str:
    """Hash a password using Argon2id."""
    result = argon2.hash(password)
    # Garantizar que siempre sea str, nunca bytes
    return result.decode() if isinstance(result, bytes) else result


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against an Argon2 hash."""
    try:
        # Normalizar a str si viene de la DB como bytes
        if isinstance(hashed_password, bytes):
            hashed_password = hashed_password.decode()
        return argon2.verify(plain_password, hashed_password)
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    # JWT spec requires 'sub' to be a string
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    # python-jose puede devolver bytes en algunas versiones; garantizar str
    return encoded_jwt.decode() if isinstance(encoded_jwt, bytes) else encoded_jwt


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT refresh token."""
    to_encode = data.copy()
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    # Add unique nonce to ensure token rotation
    to_encode.update(
        {
            "exp": expire,
            "type": "refresh",
            "nonce": secrets.token_urlsafe(16),
        }
    )
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt.decode() if isinstance(encoded_jwt, bytes) else encoded_jwt


def hash_refresh_token(token: str) -> str:
    """Hash a refresh token using SHA256 for storage."""
    return hashlib.sha256(token.encode()).hexdigest()


def verify_refresh_token(token: str, stored_hash: str) -> bool:
    """Verify a refresh token against its stored hash (constant-time)."""
    computed_hash = hash_refresh_token(token)
    return hmac.compare_digest(computed_hash, stored_hash)


def decode_token(token: str) -> TokenData | None:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id_str: str = payload.get("sub")
        email: str = payload.get("email")
        role: str = payload.get("role")
        token_type: str = payload.get("type")
        if user_id_str is None or email is None:
            return None
        # Convert sub back to int for database lookup
        user_id = int(user_id_str)
        return TokenData(user_id=user_id, email=email, role=role, token_type=token_type)
    except (JWTError, ValueError):
        return None


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme_required)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Get the current authenticated user from the JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = decode_token(token)
    if token_data is None:
        raise credentials_exception

    user = db.get(User, token_data.user_id)
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
        )
    return user


def require_admin_or_staff(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Require admin or staff role."""
    if current_user.role not in [UserRole.ADMIN, UserRole.STAFF]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions. Admin or staff role required.",
        )
    return current_user


def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Require admin role."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions. Admin role required.",
        )
    return current_user


def get_current_user_optional(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """Get the current authenticated user from the JWT token, or None if not authenticated."""
    if not token:
        return None
    token_data = decode_token(token)
    if token_data is None:
        return None
    user = db.get(User, token_data.user_id)
    if user is None or not user.is_active:
        return None
    return user
