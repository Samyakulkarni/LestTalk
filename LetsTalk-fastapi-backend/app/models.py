# app/models.py
from sqlalchemy import Column, String, Boolean, CHAR, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from uuid import uuid4


class Role(Base):
    __tablename__ = "roles"

    id: str = Column(CHAR(36), primary_key=True, default=lambda: str(uuid4()))
    name: str = Column(String(100), unique=True, index=True, nullable=False)

    # Backref from User is defined on User.role


class User(Base):
    __tablename__ = "users"

    # GUID stored as 36-character string (UUID4)
    id: str = Column(CHAR(36), primary_key=True, default=lambda: str(uuid4()))
    email: str = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password: str = Column(String(255), nullable=False)
    is_active: bool = Column(Boolean, default=True)

    # Role FK: points to roles.id (nullable to allow legacy users)
    role_id: str = Column(CHAR(36), ForeignKey("roles.id"), nullable=True)
    # relationship to Role (SQLAlchemy)
    role = relationship("Role", lazy="joined")
