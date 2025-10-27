# app/services/user_service.py
from datetime import timedelta
from typing import Dict, Optional
from uuid import uuid4

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.schemas import UserCreate
from app.repositories.user_repository import get_user_by_email, create_user
from app.core.auth import hash_password, verify_password, create_access_token
from app.core.config import settings
from app.models import User
from app.repositories.user_repository import get_user_by_id
from app.repositories.role_repository import get_role_by_id, get_role_by_name, create_role


def register_user(db: Session, user_in: UserCreate) -> User:
    """
    Register a new user:
    - validate duplicate email
    - hash password
    - generate UUID in service (so you have id immediately)
    - set is_active True
    - assign default 'user' role if not provided
    - persist via repository
    """
    if get_user_by_email(db, user_in.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(user_in.password)

    # determine role_id: use provided role_id if present, otherwise default to role named 'user'
    role_id = None
    if user_in.role_id:
        role = get_role_by_id(db, user_in.role_id)
        if not role:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role_id")
        role_id = role.id
    else:
        # ensure default role exists
        default_role = get_role_by_name(db, "user")
        if not default_role:
            default_role = create_role(db, "user")
        role_id = default_role.id

    new_user = User(id=str(uuid4()), email=user_in.email, hashed_password=hashed, is_active=True, role_id=role_id)
    return create_user(db, new_user)


def authenticate_user_and_get_token(db: Session, email: str, password: str) -> Dict[str, str]:
    """
    Authenticate user and return token payload.
    Raises 401 on failure.
    Token contains 'roles' claim (list of role names).
    """
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # get role name (user.role is eager joined in model via relationship)
    role_name = None
    if getattr(user, "role", None):
        role_name = user.role.name
    else:
        # fallback: try load role via repo
        if user.role_id:
            role = get_role_by_id(db, user.role_id)
            if role:
                role_name = role.name

    roles = [role_name] if role_name else []

    token = create_access_token(subject=user.id, roles=roles, expires_delta=access_token_expires)
    return {"access_token": token, "token_type": "bearer"}


def get_user_by_id_service(db: Session, user_id: str) -> User:
    """
    Return a User by id or raise 404 if not found.
    Keeps business logic out of controllers and centralises error handling.
    """
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
