# app/core/auth.py
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Callable

from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import get_db
from app.repositories.user_repository import get_user_by_id

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
ALGORITHM = "HS256"

# Use HTTPBearer so Swagger shows a single "Value" field (paste token)
bearer_scheme = HTTPBearer()


def hash_password(password: str) -> str:
    pw = password[:72]
    return pwd_context.hash(pw)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password[:72], hashed_password)


def create_access_token(subject: str, roles: Optional[List[str]] = None,
                        expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT token whose 'sub' claim is the user's id (string).
    Also includes 'roles' claim (list of role names).
    """
    to_encode: Dict[str, Any] = {"sub": subject}
    if roles:
        to_encode["roles"] = roles
    now = datetime.utcnow()
    expire = now + (expires_delta if expires_delta is not None else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": now, "iss": "your-api"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """
    Decode and validate JWT token. Raises HTTPException(401) on failure.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_payload_from_bearer(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme)) -> Dict[str, Any]:
    """
    Extract raw token string from HTTPBearer credentials and return decoded payload.
    Raises HTTPException(401) on failure.
    """
    token = credentials.credentials
    return decode_token(token)


def get_current_user(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
                     db: Session = Depends(get_db)):
    """
    Returns SQLAlchemy User loaded from DB via subject in token.
    Raises 401 if invalid or user not found.
    """
    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


# ------------------ Role-based dependency factories --------------------

def require_role(required_role: str) -> Callable:
    """
    Stateless role check: reads 'roles' from token payload.
    Use for fast checks when you can accept that a user's role change won't affect already-issued tokens.
    Example usage:
        @router.get("/admin", dependencies=[Depends(require_role("admin"))])
    """
    def dependency(payload: dict = Depends(get_payload_from_bearer)):
        roles = payload.get("roles", [])
        if isinstance(roles, str):
            roles = [roles]
        if required_role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return payload
    return dependency


def require_role_db(required_role: str) -> Callable:
    """
    DB-backed role check: decodes token, loads user from DB and compares current role.
    Use when role changes must take effect immediately.
    Example usage:
        @router.get("/admin", dependencies=[Depends(require_role_db("admin"))])
    """
    def dependency(payload: dict = Depends(get_payload_from_bearer), db: Session = Depends(get_db)):
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
        user = get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        user_role = getattr(user, "role", None)
        role_name = user_role.name if user_role else None
        if role_name != required_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user
    return dependency
