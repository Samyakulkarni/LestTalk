# app/controllers/user_controller.py
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, status, HTTPException, Security
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi.security import HTTPAuthorizationCredentials

from app.schemas import UserCreate, UserOut, Token, UserLogin
from app.database import get_db, Base, engine
from app.models import User
from app.services.user_service import register_user, authenticate_user_and_get_token, get_user_by_id_service
from app.core.auth import decode_token, get_current_user, bearer_scheme, get_payload_from_bearer, require_role_db, require_role
from app.repositories.user_repository import get_user_by_id

# Create tables in dev; use Alembic in production
Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/api", tags=["auth"])


class TokenIn(BaseModel):
    """Single-field input model for token verification."""
    token: str


def _serialize_user(user: User) -> Optional[Dict[str, Optional[str]]]:
    """
    Convert SQLAlchemy User -> dict matching UserOut schema:
    { id, email, is_active, role_id, role }
    Ensures 'role' is a string (role name) not a Role object.
    """
    if not user:
        return None
    role_name = None
    try:
        role_name = user.role.name if getattr(user, "role", None) else None
    except Exception:
        role_name = None

    return {
        "id": user.id,
        "email": user.email,
        "is_active": user.is_active,
        "role_id": getattr(user, "role_id", None),
        "role": role_name,
    }


@router.post(
    "/auth/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user using JSON body."""
    user = register_user(db, user_in)
    return _serialize_user(user)


@router.post(
    "/auth/login",
    response_model=Token,
    summary="Login (JSON) - returns access token"
)
def login(user_in: UserLogin, db: Session = Depends(get_db)) -> Dict[str, str]:
    """
    Single login endpoint that accepts JSON { "email", "password" } and returns:
    { "access_token": "...", "token_type": "bearer" }.
    """
    return authenticate_user_and_get_token(db, user_in.email, user_in.password)


@router.post(
    "/auth/verify",
    response_model=UserOut,
    summary="Verify a JWT provided as a single-field JSON body and return the user"
)
def verify_token(token_in: TokenIn, db: Session = Depends(get_db)):
    """
    Keep your existing JSON-body verify endpoint (useful for non-Swagger clients).
    """
    token = token_in.token or ""
    payload = decode_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return _serialize_user(user)


@router.get(
    "/users/{user_id}",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Get user by id",
)
def get_user(user_id: str, db: Session = Depends(get_db)):
    """
    Return user info (id, email, is_active) for the supplied user_id.
    """
    user = get_user_by_id_service(db, user_id)
    return _serialize_user(user)


# ------------ Protected endpoint to return current user (works with Swagger Authorize) ----------------
@router.get(
    "/auth/me",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Return the current user (from JWT)"
)
def me(current_user: User = Depends(get_current_user)):
    """
    Protected endpoint that returns the current user (id, email, is_active).
    Use this to verify the token in Swagger (/docs) after clicking Authorize.
    """
    return _serialize_user(current_user)


# ------------ Explicit verify endpoint that uses the HTTP Bearer value and returns valid true/false -----
@router.get(
    "/auth/verify-bearer",
    summary="Verify the bearer token provided in the Authorize dialog and return valid true/false"
)
def verify_bearer(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
                  db: Session = Depends(get_db)):
    """
    Returns:
      - {"valid": True, "user": {...}} when valid
      - {"valid": False, "detail": "..."} when invalid
    """
    token = credentials.credentials or ""
    try:
        payload = decode_token(token)  # decode_token raises HTTPException(401) on failure
        user_id = payload.get("sub")
        if not user_id:
            return {"valid": False, "detail": "Invalid token payload"}
        user = get_user_by_id(db, user_id)
        if not user:
            return {"valid": False, "detail": "User not found"}
        # return minimal user info (include role name if present)
        return {"valid": True, "user": _serialize_user(user)}
    except HTTPException as exc:
        # decode_token raised a 401; return a friendly object instead of raising
        return {"valid": False, "detail": exc.detail}
