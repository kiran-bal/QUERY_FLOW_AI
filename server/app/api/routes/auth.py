import os
import secrets
import time

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

router = APIRouter()
security = HTTPBearer()

# Simple in-memory session store (in production, use Redis or database)
sessions = {}

# Signing key: set QUERYFLOW_JWT_SECRET in production. The random fallback keeps
# a dev instance working but invalidates every token on restart.
JWT_SECRET = os.getenv("QUERYFLOW_JWT_SECRET") or secrets.token_hex(32)
JWT_ALGORITHM = "HS256"

# Single-user demo login. Override both in the environment before exposing the API.
DEMO_USERNAME = os.getenv("QUERYFLOW_USERNAME", "kiran")
DEMO_PASSWORD = os.getenv("QUERYFLOW_PASSWORD", "jarvis")

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    username: str

class UserResponse(BaseModel):
    username: str

def create_token(username: str) -> str:
    payload = {
        "username": username,
        "exp": time.time() + 24 * 60 * 60,  # 24 hours
        "iat": time.time()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get("username")
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    username = verify_token(credentials.credentials)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return username

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    if secrets.compare_digest(request.username, DEMO_USERNAME) and secrets.compare_digest(
        request.password, DEMO_PASSWORD
    ):
        token = create_token(request.username)
        sessions[token] = request.username
        return LoginResponse(token=token, username=request.username)
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

@router.post("/logout")
async def logout(current_user: str = Depends(get_current_user)):
    # In a real app, you'd invalidate the token
    return {"message": "Logged out successfully"}

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: str = Depends(get_current_user)):
    return UserResponse(username=current_user)
