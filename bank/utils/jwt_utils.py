from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import HTTPException, Header,Depends
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
import os
from pathlib import Path

# --- Load .env from project root ---
# Project structure: pyth/.env, service/utils/jwt_utils.py

load_dotenv()

# --- JWT Config ---
SECRET_KEY = os.getenv("JWT_SECRET_KEY","super-secret-key")
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing in environment variables!")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")  # login path for token


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        print(username,",,,,")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token: no username")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

# --- Create Token ---
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
