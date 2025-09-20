import json
import os
import bcrypt

USER_FILE = "users.json"

def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as file:
            return json.load(file)
    return {}

def save_users(users):
    with open(USER_FILE, "w") as file:
        json.dump(users, file)

def register_user(email, password):
    users = load_users()
    if email in users:
        return False  # Already registered
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    users[email] = hashed
    save_users(users)
    return True

def login_user(email, password):
    users = load_users()
    if email in users:
        stored_hash = users[email].encode()
        return bcrypt.checkpw(password.encode(), stored_hash)
    return False