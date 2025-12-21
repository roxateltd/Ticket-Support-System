import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app.database import Base, get_db
from app.main import app
from app.models import HRUser, Employee, Ticket
from app.utils.security import get_password_hash

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine"""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    os.remove("./test.db")

@pytest.fixture(scope="function")
def db_session(test_engine):
    """Create test database session"""
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    # Clean up any existing data
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture(scope="function")
def client(db_session):
    """Create test client with test database"""
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def test_admin(db_session):
    """Create test admin user"""
    admin = HRUser(
        username="testadmin",
        email="admin@test.com",
        hashed_password=get_password_hash("adminpass"),
        role="admin"
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin

@pytest.fixture(scope="function")
def test_hr_user(db_session):
    """Create test HR user"""
    hr_user = HRUser(
        username="testhr",
        email="hr@test.com",
        hashed_password=get_password_hash("hrpass"),
        role="hr"
    )
    db_session.add(hr_user)
    db_session.commit()
    db_session.refresh(hr_user)
    return hr_user

@pytest.fixture(scope="function")
def test_employee_user(db_session):
    """Create test employee user"""
    employee_user = HRUser(
        username="testemployee",
        email="employee@test.com",
        hashed_password=get_password_hash("employeepass"),
        role="employee"
    )
    db_session.add(employee_user)
    db_session.commit()
    db_session.refresh(employee_user)
    return employee_user

@pytest.fixture(scope="function")
def test_employee(db_session, test_employee_user):
    """Create test employee record"""
    employee = Employee(
        job_number="EMP001",
        first_name="John",
        last_name="Doe",
        email="employee@test.com",  # Match user email
        department="IT",
        position="Developer"
    )
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    return employee

@pytest.fixture(scope="function")
def auth_headers(client, test_admin):
    """Get authentication headers for admin"""
    response = client.post("/auth/login", data={
        "username": "testadmin",
        "password": "adminpass"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(scope="function")
def hr_auth_headers(client, test_hr_user):
    """Get authentication headers for HR user"""
    response = client.post("/auth/login", data={
        "username": "testhr",
        "password": "hrpass"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(scope="function")
def employee_auth_headers(client, test_employee_user):
    """Get authentication headers for employee user"""
    response = client.post("/auth/login", data={
        "username": "testemployee",
        "password": "employeepass"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}