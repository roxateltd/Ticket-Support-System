import pytest
from fastapi import HTTPException

class TestAuthentication:
    """Test authentication endpoints"""

    def test_login_success(self, client, test_admin):
        """Test successful login"""
        response = client.post("/auth/login", data={
            "username": "testadmin",
            "password": "adminpass"
        })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert isinstance(data["access_token"], str)

    def test_login_wrong_password(self, client, test_admin):
        """Test login with wrong password"""
        response = client.post("/auth/login", data={
            "username": "testadmin",
            "password": "wrongpassword"
        })

        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user"""
        response = client.post("/auth/login", data={
            "username": "nonexistent",
            "password": "password"
        })

        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_inactive_user(self, client, db_session, test_admin):
        """Test login with inactive user"""
        # Make user inactive
        test_admin.is_active = False
        db_session.commit()

        response = client.post("/auth/login", data={
            "username": "testadmin",
            "password": "adminpass"
        })

        assert response.status_code == 401
        assert "Inactive user" in response.json()["detail"]

    def test_register_user_admin_only(self, client, auth_headers):
        """Test user registration (admin only)"""
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "newpass123",
            "role": "employee"
        }

        response = client.post("/auth/register", json=user_data, headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert data["role"] == "employee"

    def test_register_user_duplicate_username(self, client, auth_headers, test_admin):
        """Test registration with duplicate username"""
        user_data = {
            "username": "testadmin",  # Same as existing user
            "email": "different@example.com",
            "password": "newpass123",
            "role": "employee"
        }

        response = client.post("/auth/register", json=user_data, headers=auth_headers)

        assert response.status_code == 400
        assert "Username or email already registered" in response.json()["detail"]

    def test_register_user_duplicate_email(self, client, auth_headers, test_admin):
        """Test registration with duplicate email"""
        user_data = {
            "username": "differentuser",
            "email": "admin@test.com",  # Same as existing user
            "password": "newpass123",
            "role": "employee"
        }

        response = client.post("/auth/register", json=user_data, headers=auth_headers)

        assert response.status_code == 400
        assert "Username or email already registered" in response.json()["detail"]

    def test_register_user_non_admin(self, client, employee_auth_headers):
        """Test that non-admin cannot register users"""
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "newpass123",
            "role": "employee"
        }

        response = client.post("/auth/register", json=user_data, headers=employee_auth_headers)

        assert response.status_code == 403  # Forbidden

    def test_get_current_user(self, client, auth_headers):
        """Test getting current user info"""
        response = client.get("/auth/me", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testadmin"
        assert data["email"] == "admin@test.com"
        assert data["role"] == "admin"

    def test_refresh_token(self, client, auth_headers):
        """Test token refresh"""
        response = client.post("/auth/refresh-token", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert isinstance(data["access_token"], str)

    def test_unauthorized_access(self, client):
        """Test accessing protected endpoint without token"""
        response = client.get("/auth/me")

        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]