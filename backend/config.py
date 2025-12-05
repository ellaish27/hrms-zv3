import os
from cryptography.fernet import Fernet

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or Fernet.generate_key().decode()
    
    # Database configuration for Render PostgreSQL
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    
    SQLALCHEMY_DATABASE_URI = DATABASE_URL or 'sqlite:///hrms.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Encryption setup
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY') or Fernet.generate_key()
    FERNET = Fernet(ENCRYPTION_KEY)
    
    # Security settings
    LOGIN_ATTEMPTS_LIMIT = 5
    LOCKOUT_TIME = 15 * 60  # 15 minutes in seconds
