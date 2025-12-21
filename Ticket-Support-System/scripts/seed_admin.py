#!/usr/bin/env python
"""Script to seed an admin user with a pre-hashed password"""

import sys
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import SessionLocal
from app.models.user import User
from app.models.ticket import Ticket  # Import Ticket to ensure relationship is registered

# Pre-generated argon2 hash for password 'admin123'
# This hash is compatible with passlib's argon2 implementation
ADMIN_PASSWORD_HASH = "$argon2id$v=19$m=65536,t=3,p=4$2JuTMub8P+f8H4NQSqm1dg$5lg2fHHeN5CJPOuDpQk739Fsw5vGzeYELMOTvNjZVHA"

def seed_admin():
    """Seed admin user"""
    db = SessionLocal()
    try:
        # Check if admin user already exists
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print("✅ Admin user already exists")
            print(f"   Username: admin")
            print(f"   Email: {admin.email}")
            print(f"   Role: {admin.role}")
            return
        
        # Create admin user
        admin_user = User(
            username="admin",
            email="admin@ticketsupport.com",
            password_hash=ADMIN_PASSWORD_HASH,
            role="Admin"
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("✅ Admin user created successfully!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   Email: admin@ticketsupport.com")
        print("   Role: Admin")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating admin user: {str(e)}")
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    seed_admin()
