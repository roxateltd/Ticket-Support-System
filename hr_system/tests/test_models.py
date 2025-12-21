import pytest
from app.utils.security import verify_password, get_password_hash, create_access_token
from app.models import HRUser, Employee
from jose import jwt
import os
from dotenv import load_dotenv

load_dotenv()

class TestSecurityUtils:
    """Test security utility functions"""

    def test_password_hashing(self):
        """Test password hashing and verification"""
        password = "testpassword123"

        # Hash password
        hashed = get_password_hash(password)
        assert hashed != password
        assert isinstance(hashed, str)

        # Verify correct password
        assert verify_password(password, hashed) == True

        # Verify incorrect password
        assert verify_password("wrongpassword", hashed) == False

    def test_access_token_creation(self):
        """Test JWT access token creation"""
        test_data = {"sub": "testuser", "role": "admin"}

        token = create_access_token(test_data)

        assert isinstance(token, str)
        assert len(token) > 0

        # Decode token to verify contents
        secret_key = os.getenv("JWT_SECRET_KEY")
        algorithm = os.getenv("JWT_ALGORITHM", "HS256")

        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
        assert payload["sub"] == "testuser"
        assert payload["role"] == "admin"
        assert "exp" in payload  # Expiration should be set

class TestHRUserModel:
    """Test HRUser model functionality"""

    def test_user_creation(self, db_session):
        """Test creating a new HR user"""
        from app.utils.security import get_password_hash

        user = HRUser(
            username="testuser",
            email="test@example.com",
            hashed_password=get_password_hash("password123"),
            role="employee"
        )

        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.role == "employee"
        assert user.is_active == True

    def test_password_verification(self, db_session):
        """Test password verification on user model"""
        from app.utils.security import get_password_hash

        user = HRUser(
            username="testuser",
            email="test@example.com",
            hashed_password=get_password_hash("password123"),
            role="employee"
        )

        assert user.verify_password("password123") == True
        assert user.verify_password("wrongpassword") == False

    def test_set_password(self, db_session):
        """Test password setting functionality"""
        user = HRUser(
            username="testuser",
            email="test@example.com",
            hashed_password="oldhash",
            role="employee"
        )

        user.set_password("newpassword123")

        assert user.hashed_password != "oldhash"
        assert user.verify_password("newpassword123") == True
        assert user.verify_password("oldpassword") == False

class TestEmployeeModel:
    """Test Employee model functionality"""

    def test_employee_creation(self, db_session):
        """Test creating a new employee"""
        employee = Employee(
            job_number="EMP001",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            department="IT",
            position="Developer"
        )

        db_session.add(employee)
        db_session.commit()
        db_session.refresh(employee)

        assert employee.id is not None
        assert employee.job_number == "EMP001"
        assert employee.first_name == "John"
        assert employee.last_name == "Doe"
        assert employee.full_name == "John Doe"
        assert employee.is_active == True

    def test_employee_soft_delete(self, db_session):
        """Test employee soft deletion"""
        employee = Employee(
            job_number="EMP001",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            department="IT",
            position="Developer"
        )

        db_session.add(employee)
        db_session.commit()

        # Soft delete
        employee.is_active = False
        db_session.commit()

        # Should not be found in active queries
        active_employee = db_session.query(Employee).filter(
            Employee.is_active == True,
            Employee.job_number == "EMP001"
        ).first()

        assert active_employee is None