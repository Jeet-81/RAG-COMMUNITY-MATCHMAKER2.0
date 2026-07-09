import sqlite3
import json
from typing import List, Optional
from pathlib import Path
from app.config import settings
from app.models import UserProfileCreate, UserProfile

def get_db_connection():
    # Ensure the parent directory of the database file exists
    settings.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            college TEXT NOT NULL,
            skills TEXT NOT NULL,
            interests TEXT NOT NULL,
            experience TEXT NOT NULL,
            github TEXT NOT NULL,
            bio TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_user(profile: UserProfileCreate) -> UserProfile:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (name, college, skills, interests, experience, github, bio)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        profile.name,
        profile.college,
        json.dumps(profile.skills),
        json.dumps(profile.interests),
        profile.experience,
        profile.github,
        profile.bio
    ))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    
    return UserProfile(
        id=user_id,
        name=profile.name,
        college=profile.college,
        skills=profile.skills,
        interests=profile.interests,
        experience=profile.experience,
        github=profile.github,
        bio=profile.bio
    )

def get_user(user_id: int) -> Optional[UserProfile]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
        
    return UserProfile(
        id=row['id'],
        name=row['name'],
        college=row['college'],
        skills=json.loads(row['skills']),
        interests=json.loads(row['interests']),
        experience=row['experience'],
        github=row['github'],
        bio=row['bio']
    )

def get_users() -> List[UserProfile]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    conn.close()
    
    users = []
    for row in rows:
        users.append(UserProfile(
            id=row['id'],
            name=row['name'],
            college=row['college'],
            skills=json.loads(row['skills']),
            interests=json.loads(row['interests']),
            experience=row['experience'],
            github=row['github'],
            bio=row['bio']
        ))
    return users

def get_users_by_ids(user_ids: List[int]) -> List[UserProfile]:
    if not user_ids:
        return []
    
    conn = get_db_connection()
    cursor = conn.cursor()
    # Create placeholders (?, ?, ?)
    placeholders = ",".join("?" for _ in user_ids)
    query = f"SELECT * FROM users WHERE id IN ({placeholders})"
    cursor.execute(query, user_ids)
    rows = cursor.fetchall()
    conn.close()
    
    # Store profiles in a dictionary for fast lookup by ID
    profile_map = {}
    for row in rows:
        profile_map[row['id']] = UserProfile(
            id=row['id'],
            name=row['name'],
            college=row['college'],
            skills=json.loads(row['skills']),
            interests=json.loads(row['interests']),
            experience=row['experience'],
            github=row['github'],
            bio=row['bio']
        )
        
    # Return profiles in the exact order requested by user_ids
    return [profile_map[uid] for uid in user_ids if uid in profile_map]
