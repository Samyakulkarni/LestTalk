# app/controllers/role_controller.py
from typing import List

from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session

from app.schemas import RoleCreate, RoleOut
from app.database import get_db, Base, engine
from app.services.role_service import create_role_service, list_roles_service, get_role_service
from app.core.auth import require_role_db

# Create tables in dev; use Alembic in production
Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/api/roles", tags=["roles"])


@router.post("/", response_model=RoleOut, status_code=status.HTTP_201_CREATED, summary="Create a role")
def create_role(role_in: RoleCreate, db: Session = Depends(get_db), _admin=Depends(require_role_db("Admin"))):
    """
    Create a role. Protected by DB-backed admin check.
    """
    return create_role_service(db, role_in.name)


@router.get("/", response_model=List[RoleOut], summary="List all roles")
def list_roles(db: Session = Depends(get_db), _admin=Depends(require_role_db("Admin"))):
    """
    List all roles. Admin-only.
    """
    return list_roles_service(db)


@router.get("/{role_id}", response_model=RoleOut, summary="Get role by id")
def get_role(role_id: str, db: Session = Depends(get_db), _admin=Depends(require_role_db("Admin"))):
    """
    Get a role by id. Admin-only.
    """
    return get_role_service(db, role_id)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a role")
def delete_role(role_id: str, db: Session = Depends(get_db), _admin=Depends(require_role_db("Admin"))):
    """
    Delete a role (admin-only). Returns 204 No Content on success.
    Note: this will fail if there are users referencing the role (FK constraint) unless you reassign them first.
    """
    role = get_role_service(db, role_id)  # raises 404 if not found
    # delete and commit
    db.delete(role)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
