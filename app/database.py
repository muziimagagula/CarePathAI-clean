# database.py

import sqlite3
from hashlib import sha256

def connect():
    return sqlite3.connect("users.db", check_same_thread=False)

def create_user_table():
    with connect() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                verified INTEGER DEFAULT 0,
                verification_code TEXT
            )
        ''')

def add_user(email, password_hash, verification_code):
    with connect() as conn:
        conn.execute("INSERT INTO users (email, password, verification_code) VALUES (?, ?, ?)",
                     (email, password_hash, verification_code))

def verify_user(email, code):
    with connect() as conn:
        cur = conn.execute("SELECT * FROM users WHERE email=? AND verification_code=?", (email, code))
        user = cur.fetchone()
        if user:
            conn.execute("UPDATE users SET verified=1 WHERE email=?", (email,))
            return True
    return False

def get_user(email):
    with connect() as conn:
        cur = conn.execute("SELECT * FROM users WHERE email=?", (email,))
        return cur.fetchone()

def update_password(email, password_hash):
    with connect() as conn:
        conn.execute("UPDATE users SET password=? WHERE email=?", (password_hash, email))

# ⬇️ ADD THIS OUTSIDE any function
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "sqlite:///./users.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()