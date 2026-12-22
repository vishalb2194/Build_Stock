import os
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .models import User
from .database import get_db
SECRET=os.getenv("SECRET_KEY","dev-only-change-me")
pwd=CryptContext(schemes=["bcrypt"],deprecated="auto")
oauth=OAuth2PasswordBearer(tokenUrl="/auth/login")
def hash_password(p): return pwd.hash(p)
def verify_password(p,h): return pwd.verify(p,h)
def create_token(u):
    exp=datetime.now(timezone.utc)+timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES","480")))
    return jwt.encode({"sub":str(u.id),"role":u.role,"exp":exp},SECRET,algorithm="HS256")
def current_user(token:str=Depends(oauth),db:Session=Depends(get_db)):
    try: uid=int(jwt.decode(token,SECRET,algorithms=["HS256"])["sub"])
    except Exception: raise HTTPException(401,"Invalid or expired token")
    u=db.get(User,uid)
    if not u or not u.active: raise HTTPException(401,"Inactive user")
    return u
def require_roles(*roles):
    def check(u:User=Depends(current_user)):
        if u.role not in roles: raise HTTPException(403,"Insufficient permissions")
        return u
    return check
