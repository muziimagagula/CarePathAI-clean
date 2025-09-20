# config.py
from decouple import config

# Flask secret key for session management
SECRET_KEY = config("SECRET_KEY")

# Salt for password hashing
SECURITY_PASSWORD_SALT = config("dCiXUP-l8u6hkIL-NOt9Eg")

# Email settings for sending verification and reset links
EMAIL_ADDRESS = config("EMAIL_ADDRESS")
EMAIL_PASSWORD = config("EMAIL_PASSWORD")
SMTP_SERVER = config("SMTP_SERVER")
SMTP_PORT = config("SMTP_PORT", cast=int)