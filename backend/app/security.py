from datetime import datetime,timedelta,timezone
from jose import jwt,JWTError
from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from .config import settings
bearer=HTTPBearer(auto_error=False)
def create_token(username):
    return jwt.encode({"sub":username,"exp":datetime.now(timezone.utc)+timedelta(hours=10)},settings.jwt_secret,algorithm="HS256")
def require_admin(credentials:HTTPAuthorizationCredentials=Depends(bearer)):
    if not credentials: raise HTTPException(401,detail="ログインしてください")
    try:
        payload=jwt.decode(credentials.credentials,settings.jwt_secret,algorithms=["HS256"])
        if payload.get("sub")!=settings.admin_username: raise HTTPException(401,detail="認証に失敗しました")
    except JWTError: raise HTTPException(401,detail="認証の有効期限が切れています")
    return payload["sub"]
