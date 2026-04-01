from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from core.auth import authenticate_user, create_access_token, decode_token
from typing import Optional

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = decode_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    return user


class LoginRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: str


from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

@router.post("/login")
async def login(request: Request):
    email = None
    password = None
    
    content_type = request.headers.get("Content-Type", "")
    
    if "application/json" in content_type:
        try:
            data = await request.json()
            email = data.get("email") or data.get("username")
            password = data.get("password")
        except Exception:
            pass
    elif "application/x-www-form-urlencoded" in content_type:
        try:
            form_data = await request.form()
            email = form_data.get("username")
            password = form_data.get("password")
        except Exception:
            pass

    if not email or not password:
        raise HTTPException(status_code=400, detail="Missing username or password")

    user = authenticate_user(email, password)
    
    # Convenience shorthands for demo purposes
    if not user:
        if email == "admin":
            user = authenticate_user("admin@greengrid.io", password)
        elif email == "manager":
            user = authenticate_user("manager@greengrid.io", password)
        
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_access_token({"sub": user["email"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
            "avatar": user["avatar"],
        },
    }
