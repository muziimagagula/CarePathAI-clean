from datetime import datetime, timedelta
from jose import jwt

SECRET_KEY = " 862GNr2fOzCtK3uMqZqq-gGP_IY_MJfrZ-_rOwcQaKo"  # Make sure this matches across your project
ALGORITHM = "HS256"

def create_verification_token(email: str, expires_delta: timedelta = timedelta(hours=24)) -> str:
    expire = datetime.utcnow() + expires_delta
    to_encode = {"sub": email, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

import bcrypt
from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import HTTPException, status
from passlib.context import CryptContext

# Constants
SECRET_KEY = " 862GNr2fOzCtK3uMqZqq-gGP_IY_MJfrZ-_rOwcQaKo"  # TODO: Use os.getenv or decouple.config in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 1 hour
EMAIL_VERIFICATION_EXPIRE_MINUTES = 60 * 24  # 24 hours

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# 1. Hash password using passlib
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


# 2. Verify password using passlib
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# 3. Alternative manual hashing (optional)
def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()


# 4. Create JWT access token
def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# 5. Create JWT email verification token
def generate_verification_token(email: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=EMAIL_VERIFICATION_EXPIRE_MINUTES)
    to_encode = {"sub": email, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# 6. Verify email verification token
def verify_verification_token(token: str) -> str:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token: no email found")
        return email
    except JWTError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired verification token")


# 7. Decode access token
def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


# 8. General token verification
def verify_token(token: str) -> str:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=400, detail="Invalid token: no email")
        return email
    except JWTError:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    # Add this at the bottom of auth.py or just below the create_access_token function

    def create_verification_token(email: str, expires_delta: timedelta = timedelta(hours=24)) -> str:
        to_encode = {"sub": email, "exp": datetime.utcnow() + expires_delta}
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
