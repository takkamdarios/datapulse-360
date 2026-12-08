"""JWT authentication and role-based access control."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from backend.app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)

ROLE_PLATFORM_ADMIN = "platform_admin"
ROLE_DATA_ENGINEER = "data_engineer"
ROLE_DATA_ANALYST = "data_analyst"
ROLE_APPLICATION_OWNER = "application_owner"
ROLE_CISO = "ciso"
ROLE_EXECUTIVE = "executive_viewer"

# Demo users only — fictional EuroTrans identities (local development).
DEMO_USERS: dict[str, dict[str, Any]] = {
    "admin": {
        "username": "admin",
        "full_name": "Platform Admin",
        "hashed_password": "$2b$12$OvMgoGsIIWPJOHB3giXCPe/GC5zfVOqMrlei154SQd8JGkUoB02w2",
        "roles": [ROLE_PLATFORM_ADMIN],
        "department_id": None,
    },
    "analyst": {
        "username": "analyst",
        "full_name": "Data Analyst",
        "hashed_password": "$2b$12$cNUVrdy.3z96B2w3VrYOyuQTJM/Wh0qZsVJhjH4sPp.u9EscL81Be",
        "roles": [ROLE_DATA_ANALYST],
        "department_id": None,
    },
    "owner": {
        "username": "owner",
        "full_name": "Application Owner",
        "hashed_password": "$2b$12$NUnWNIXqMKL5K9FNW0LUFuWh6NV8Q6CVt1EwqcNEksxQQl4fiZ/Oa",
        "roles": [ROLE_APPLICATION_OWNER],
        "department_id": "DEP-IT",
    },
    "ciso": {
        "username": "ciso",
        "full_name": "Chief Information Security Officer",
        "hashed_password": "$2b$12$IRgVgYFzb21lfyVxjEjyO.5SAARCnYoHVIoZgmTHDgcKLVtaYs.2u",
        "roles": [ROLE_CISO],
        "department_id": None,
    },
    "exec": {
        "username": "exec",
        "full_name": "Executive Viewer",
        "hashed_password": "$2b$12$ssbv5chWaRarQ9inw6D3zuECr7NBxemSTeOCCkm039xJE65IAS1fS",
        "roles": [ROLE_EXECUTIVE],
        "department_id": None,
    },
}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    roles: list[str]


class TokenUser(BaseModel):
    username: str
    full_name: str
    roles: list[str]
    department_id: str | None = None


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
    user = DEMO_USERS.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(subject: str, roles: list[str], department_id: str | None = None) -> tuple[str, int]:
    settings = get_settings()
    expire_minutes = settings.access_token_expire_minutes
    expire = datetime.now(UTC) + timedelta(minutes=expire_minutes)
    payload = {
        "sub": subject,
        "roles": roles,
        "department_id": department_id,
        "exp": expire,
        "iat": datetime.now(UTC),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, expire_minutes * 60


def get_current_user(token: Annotated[str | None, Depends(oauth2_scheme)]) -> TokenUser:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        username = payload.get("sub")
        if not username or username not in DEMO_USERS:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")
        user = DEMO_USERS[username]
        return TokenUser(
            username=username,
            full_name=user["full_name"],
            roles=list(payload.get("roles") or user["roles"]),
            department_id=payload.get("department_id") or user.get("department_id"),
        )
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token") from exc


def require_roles(*allowed: str):
    allowed_set = set(allowed)

    def _dep(user: Annotated[TokenUser, Depends(get_current_user)]) -> TokenUser:
        if ROLE_PLATFORM_ADMIN in user.roles:
            return user
        if allowed_set.isdisjoint(set(user.roles)):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user

    return _dep
