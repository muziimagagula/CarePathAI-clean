from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.auth import generate_verification_token
from app.email_utils import send_email

router = APIRouter()

@router.post("/request-password-reset")
def request_password_reset(email: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    token = generate_verification_token(email)
    reset_link = f"http://localhost:8000/reset-password?token={token}"

    send_email(
        to_email=email,
        subject="Password Reset Request",
        body=f"Click the link below to reset your password:\n\n{reset_link}"
    )

    return {"message": "Password reset email sent."}