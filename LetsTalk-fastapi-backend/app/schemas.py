# app/schemas.py
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional


class UserCreate(BaseModel):
    """Schema for user registration request."""
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=72, description="Password (6-72 chars)")
    # optional role_id if you want to assign on creation (admins only)
    role_id: Optional[str] = None

    @validator("password")
    def validate_password_length(cls, v):
        if len(v) > 72:
            raise ValueError("Password cannot exceed 72 characters for bcrypt hashing")
        return v


class UserOut(BaseModel):
    """Schema for returning user data (response)."""
    id: str
    email: EmailStr
    is_active: bool
    role_id: Optional[str] = None
    role: Optional[str] = None  # human-readable role name

    # Pydantic v2-compatible config to allow reading from SQLAlchemy objects
    model_config = {"from_attributes": True}


class Token(BaseModel):
    """Schema for returning JWT token after successful login."""
    access_token: str
    token_type: str


# Role schemas
class RoleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class RoleOut(BaseModel):
    id: str
    name: str

    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    """Schema for user login request."""
    email: EmailStr
    password: str = Field(
        ...,
        min_length=6,
        max_length=72,
        description="Password must be between 6 and 72 characters"
    )

    @validator("password")
    def validate_password_length(cls, v):
        if len(v) > 72:
            raise ValueError("Password cannot exceed 72 characters")
        return v    
