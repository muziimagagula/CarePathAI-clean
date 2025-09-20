from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.auth import verify_verification_token

router = APIRouter()

@router.get("/verify")
def verify_email(token: str, db: Session = Depends(get_db)):
    # Decode and verify token
    email = verify_verification_token(token)
    if email is None:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    # Find the user and verify them
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_verified:
        return {"message": "Account already verified."}

    user.is_verified = True
    db.commit()
    return {"message": "Email verification successful. You can now log in."}