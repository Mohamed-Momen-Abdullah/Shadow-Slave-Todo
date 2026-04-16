import hashlib
import sqlite3
from src.core.database import get_connection

def hash_password(password: str) -> str:
    """Creates a secure SHA-256 hash of the password."""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username: str, password: str) -> tuple[bool, str]:
    """Creates a new user in the database."""
    hashed_pw = hash_password(password)
    
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)', 
                (username, hashed_pw)
            )
            conn.commit()
            return True, "User registered successfully. Welcome to the Nightmare."
        except sqlite3.IntegrityError:
            return False, "Username already exists."

def login_user(username: str, password: str) -> tuple[bool, int]:
    """Authenticates a user and returns their user_id if successful."""
    hashed_pw = hash_password(password)
    
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id FROM users WHERE username = ? AND password_hash = ?', 
            (username, hashed_pw)
        )
        result = cursor.fetchone()
        
        if result:
            return True, result[0]  # Return True and the user_id
        return False, -1  # Return False if login fails