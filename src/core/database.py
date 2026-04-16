import sqlite3
from src.config import DB_PATH

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Enforce foreign key constraints in SQLite
        cursor.execute('PRAGMA foreign_keys = ON;')
        
        # 1. Users Table (Now supports multiple players)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                rank TEXT DEFAULT 'Dormant',
                soul_shards INTEGER DEFAULT 0,
                is_saturated BOOLEAN DEFAULT 0
            )
        ''')
        
        # 2. Tasks Table (Now linked to a specific user_id)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                difficulty TEXT DEFAULT 'Medium',
                base_reward INTEGER DEFAULT 20,
                is_completed BOOLEAN DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        conn.commit()