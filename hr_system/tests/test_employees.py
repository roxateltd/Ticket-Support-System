import pytest
import uuid

class TestEmployeeEndpoints:
    """Test employee CRUD endpoints"""

    def test_create_employee_admin(self, client, auth_headers):
        """Test creating employee as admin"""
        employee_data = {
            "job_number": "EMP001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "department": "IT",
            "position": "Developer"
        }

        response = client.post("/employees/", json=employee_data, headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["job_number"] == "EMP001"
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"
        assert data["email"] == "john.doe@example.com"
        assert data["department"] == "IT"
        assert data["position"] == "Developer"
        assert data["is_active"] == True
        assert "id" in data

    def test_create_employee_hr(self, client, hr_auth_headers):
        """Test creating employee as HR user"""
        employee_data = {
            "job_number": "EMP002",
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@example.com",
            "department": "HR",
            "position": "Manager"
        }

        response = client.post("/employees/", json=employee_data, headers=hr_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["job_number"] == "EMP002"

    def test_create_employee_employee_denied(self, client, employee_auth_headers):
        """Test that regular employee cannot create employees"""
        employee_data = {
            "job_number": "EMP003",
            "first_name": "Bob",
            "last_name": "Wilson",
            "email": "bob.wilson@example.com",
            "department": "Sales",
            "position": "Rep"
        }

        response = client.post("/employees/", json=employee_data, headers=employee_auth_headers)

        assert response.status_code == 403  # Forbidden

    def test_create_employee_duplicate_job_number(self, client, auth_headers):
        """Test creating employee with duplicate job number"""
        # Create first employee
        employee_data = {
            "job_number": "EMP001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "department": "IT",
            "position": "Developer"
        }
        client.post("/employees/", json=employee_data, headers=auth_headers)

        # Try to create another with same job number
        employee_data2 = {
            "job_number": "EMP001",  # Same job number
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@example.com",
            "department": "HR",
            "position": "Manager"
        }

        response = client.post("/employees/", json=employee_data2, headers=auth_headers)

        assert response.status_code == 400  # Should fail due to unique constraint

    def test_get_employees_admin(self, client, auth_headers, test_employee):
        """Test getting all employees as admin"""
        response = client.get("/employees/", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "employees" in data
        assert "total" in data
        assert len(data["employees"]) >= 1

    def test_get_employee_by_id(self, client, auth_headers, test_employee):
        """Test getting specific employee by ID"""
        response = client.get(f"/employees/{test_employee.id}", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_employee.id)
        assert data["job_number"] == test_employee.job_number

    def test_get_employee_not_found(self, client, auth_headers):
        """Test getting non-existent employee"""
        fake_id = str(uuid.uuid4())
        response = client.get(f"/employees/{fake_id}", headers=auth_headers)

        assert response.status_code == 404
        assert "Employee not found" in response.json()["detail"]

    def test_update_employee(self, client, auth_headers, test_employee):
        """Test updating employee information"""
        update_data = {
            "first_name": "Johnny",
            "department": "Engineering"
        }

        response = client.put(f"/employees/{test_employee.id}", json=update_data, headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "Johnny"
        assert data["department"] == "Engineering"
        assert data["last_name"] == test_employee.last_name  # Unchanged

    def test_delete_employee(self, client, auth_headers, test_employee):
        """Test soft deleting employee"""
        employee_id = str(test_employee.id)  # Store ID before API call
        response = client.delete(f"/employees/{employee_id}", headers=auth_headers)

        assert response.status_code == 200
        assert "Employee deactivated successfully" in response.json()["message"]

        # Verify employee is deactivated
        response = client.get(f"/employees/{employee_id}", headers=auth_headers)
        assert response.status_code == 404

    def test_search_employees(self, client, auth_headers, test_employee):
        """Test employee search functionality"""
        # Create another employee for search testing
        employee_data = {
            "job_number": "EMP002",
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@example.com",
            "department": "HR",
            "position": "Manager"
        }
        client.post("/employees/", json=employee_data, headers=auth_headers)

        # Search by name
        response = client.get("/employees/?q=John", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["employees"]) >= 1
        assert data["employees"][0]["first_name"] == "John"

        # Search by department
        response = client.get("/employees/?department=IT", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["employees"]) >= 1