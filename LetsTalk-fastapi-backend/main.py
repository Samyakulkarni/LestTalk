# main.py
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app.controllers.user_controller import router as user_router
from app.controllers.role_controller import router as role_router 
from app.core.config import settings

# auth helper: loads current user from DB using the token subject
from app.core.auth import get_current_user

app = FastAPI(title="FastAPI JWT Auth", version="0.1.0", description="API with Bearer JWT auth")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)   #user router
app.include_router(role_router)  #role router




