from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models import User
from app.auth import get_password_hash, create_verification_token
from app.database import get_db
from app.utils.email_verification import send_verification_email
from schemas import UserCreate

router = APIRouter()

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash the password
    hashed_password = get_password_hash(user.password)

    # Create user object (unverified at first)
    new_user = User(
        email=user.email,
        hashed_password=hashed_password,
        is_verified=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Generate token and send email
    token = create_verification_token(user.email)
    send_verification_email(user.email, token)

    return {"message": "Registration successful. Please check your email to verify your account."}