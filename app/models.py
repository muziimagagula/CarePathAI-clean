# models.py

from pydantic import BaseModel, EmailStr
from typing import Optional

class User(BaseModel):
    email: EmailStr
    password: str
    is_verified: bool = False
    verification_token: Optional[str] = None
    reset_token: Optional[str] = None