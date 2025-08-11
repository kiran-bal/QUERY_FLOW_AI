from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import jwt
import time
from typing import Optional

router = APIRouter()
security = HTTPBearer()

# Simple in-memory session store (in production, use Redis or database)
sessions = {}

# JWT secret (in production, use environment variable)
JWT_SECRET = "queryflow-secret-key"
JWT_ALGORITHM = "HS256"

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

def verify_token(token: str) -> Optional[str]:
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
    if request.username == "kiran" and request.password == "jarvis":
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
