# app/services/role_service.py
from typing import List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.role_repository import get_role_by_name, create_role, list_roles, get_role_by_id
from app.models import Role


def create_role_service(db: Session, name: str) -> Role:
    existing = get_role_by_name(db, name)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role already exists")
    return create_role(db, name)


def list_roles_service(db: Session) -> List[Role]:
    return list_roles(db)


def get_role_service(db: Session, role_id: str) -> Role:
    role = get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role
