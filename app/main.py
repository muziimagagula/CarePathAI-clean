import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import login, verify, reset_request, reset_password, register
from app.database import Base, engine

app = FastAPI()

# Create DB tables
Base.metadata.create_all(bind=engine)

# Allow frontend to connect (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Use specific domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include your route files
app.include_router(auth.router, tags=["Authentication"])
app.include_router(verify.router, tags=["Email Verification"])
app.include_router(forgot_password.router, tags=["Forgot Password"])
app.include_router(reset_password.router, tags=["Reset Password"])

@app.get("/")
def read_root():
    return {"message": "CarePath API is running"}