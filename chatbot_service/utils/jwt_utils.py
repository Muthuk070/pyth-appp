from pathlib import Path
from dotenv import load_dotenv
import os
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from fastapi import HTTPException,Depends

# ------------------------------
# Load .env from project root
# ------------------------------

load_dotenv()

# ------------------------------
# JWT Configuration
# ------------------------------
SECRET_KEY = os.getenv("JWT_SECRET_KEY","super-secret-key")
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing in environment variables!")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ------------------------------
# Token Verification
# ------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/chatbot") 


def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token: no username")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
'''
def verify_token(authorization: str = Header(None)) -> str:
    print("🔹 Authorization header:", authorization)
    print("🔹 SECRET_KEY:", SECRET_KEY)

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        print("🔹 Decoded payload:", payload)
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token: no username")
        return username
    except JWTError as e:
        print("❌ JWT Decode Error:", e)
        raise HTTPException(status_code=401, detail="Invalid or expired token")
        '''