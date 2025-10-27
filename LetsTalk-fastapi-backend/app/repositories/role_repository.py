# app/repositories/role_repository.py
from typing import Optional, List
from sqlalchemy.orm import Session
from uuid import uuid4

from app.models import Role


def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    return db.query(Role).filter(Role.name == name).first()


def get_role_by_id(db: Session, role_id: str) -> Optional[Role]:
    return db.query(Role).filter(Role.id == role_id).first()


def list_roles(db: Session) -> List[Role]:
    return db.query(Role).order_by(Role.name).all()


def create_role(db: Session, name: str) -> Role:
    new_role = Role(id=str(uuid4()), name=name)
    db.add(new_role)
    db.commit()
    db.refresh(new_role)
    return new_role
