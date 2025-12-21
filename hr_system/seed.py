#!/usr/bin/env python3
"""
Seed script to create initial admin user
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, Base, engine
from app.models import HRUser
from app.utils.security import get_password_hash

def create_admin_user():
    # Create tables first
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if admin user already exists
        admin_user = db.query(HRUser).filter(HRUser.username == "admin").first()
        if admin_user:
            print("Admin user already exists")
            return

        # Create admin user
        hashed_password = get_password_hash("admin")
        admin = HRUser(
            username="admin",
            email="admin@example.com",
            hashed_password=hashed_password,
            role="admin"
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print(f"Admin user created: {admin.username} (ID: {admin.id})")
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()