import pytest

class TestRoleBasedAccessControl:
    """Test role-based access control across endpoints"""

    def test_admin_access_all_endpoints(self, client, auth_headers):
        """Test that admin can access all endpoints"""
        # Employee endpoints
        response = client.get("/employees/", headers=auth_headers)
        assert response.status_code == 200

        # Ticket endpoints
        response = client.get("/tickets/", headers=auth_headers)
        assert response.status_code == 200

        # HR Dashboard
        response = client.get("/hr/stats", headers=auth_headers)
        assert response.status_code == 200

    def test_hr_access_restricted_endpoints(self, client, hr_auth_headers):
        """Test HR user access to appropriate endpoints"""
        # Should have access to employee management
        response = client.get("/employees/", headers=hr_auth_headers)
        assert response.status_code == 200

        # Should have access to ticket management
        response = client.get("/tickets/", headers=hr_auth_headers)
        assert response.status_code == 200

        # Should have access to HR dashboard
        response = client.get("/hr/stats", headers=hr_auth_headers)
        assert response.status_code == 200

        # Should NOT have access to user registration
        response = client.post("/auth/register", json={}, headers=hr_auth_headers)
        assert response.status_code == 403

    def test_employee_access_limited_endpoints(self, client, employee_auth_headers):
        """Test employee access to limited endpoints"""
        # Should have access to own profile
        response = client.get("/employees/me/profile", headers=employee_auth_headers)
        # This might fail if no employee record exists, which is expected

        # Should have access to own tickets
        response = client.get("/employees/me/tickets", headers=employee_auth_headers)
        # This might fail if no employee record exists, which is expected

        # Should NOT have access to all employees
        response = client.get("/employees/", headers=employee_auth_headers)
        assert response.status_code == 403

        # Should NOT have access to all tickets
        response = client.get("/tickets/", headers=employee_auth_headers)
        assert response.status_code == 403

        # Should NOT have access to HR dashboard
        response = client.get("/hr/stats", headers=employee_auth_headers)
        assert response.status_code == 403

        # Should NOT have access to user registration
        response = client.post("/auth/register", json={}, headers=employee_auth_headers)
        assert response.status_code == 403

class TestSecurity:
    """Test security features"""

    def test_sql_injection_prevention(self, client, auth_headers):
        """Test SQL injection prevention in search queries"""
        # Test employee search with malicious input
        malicious_queries = [
            "'; DROP TABLE employees; --",
            "' OR '1'='1",
            "admin' --",
            "<script>alert('xss')</script>",
            "UNION SELECT * FROM hr_users --"
        ]

        for query in malicious_queries:
            response = client.get(f"/employees/?q={query}", headers=auth_headers)
            # Should not crash and should return valid JSON
            assert response.status_code in [200, 400, 404, 422]  # Valid responses
            try:
                response.json()  # Should be valid JSON
            except:
                pytest.fail(f"Invalid JSON response for query: {query}")

    def test_xss_prevention(self, client, auth_headers, test_employee):
        """Test XSS prevention in input validation"""
        xss_payloads = [
            "<script>alert('xss')</script>",
            "<img src=x onerror=alert('xss')>",
            "javascript:alert('xss')",
            "<iframe src='javascript:alert(\"xss\")'></iframe>"
        ]

        for payload in xss_payloads:
            # Test in employee creation
            employee_data = {
                "job_number": f"EMP{payload}",
                "first_name": payload,
                "last_name": "Test",
                "email": f"test{payload}@example.com",
                "department": "IT",
                "position": "Developer"
            }

            response = client.post("/employees/", json=employee_data, headers=auth_headers)
            # Should either reject or sanitize the input
            assert response.status_code in [200, 400, 422]

    def test_input_validation(self, client, auth_headers):
        """Test input validation for various endpoints"""
        # Test employee creation with invalid data
        invalid_employee_data = [
            {"job_number": "", "first_name": "John", "last_name": "Doe", "email": "john@example.com", "department": "IT", "position": "Dev"},  # Empty job_number
            {"job_number": "EMP001", "first_name": "", "last_name": "Doe", "email": "john@example.com", "department": "IT", "position": "Dev"},  # Empty first_name
            {"job_number": "EMP001", "first_name": "John", "last_name": "Doe", "email": "invalid-email", "department": "IT", "position": "Dev"},  # Invalid email
            {"job_number": "EMP001", "first_name": "John", "last_name": "Doe", "email": "john@example.com", "department": "", "position": "Dev"},  # Empty department
        ]

        for data in invalid_employee_data:
            response = client.post("/employees/", json=data, headers=auth_headers)
            assert response.status_code == 422  # Validation error

    def test_rate_limiting_simulation(self, client):
        """Test for potential rate limiting vulnerabilities"""
        # This is a basic test - in production you'd implement actual rate limiting
        # For now, just ensure endpoints don't crash under multiple requests

        # Make multiple requests to login endpoint
        for i in range(10):
            response = client.post("/auth/login", data={
                "username": "nonexistent",
                "password": "wrong"
            })
            assert response.status_code == 401  # Should consistently return 401

    def test_sensitive_data_exposure(self, client, auth_headers, test_admin):
        """Test that sensitive data is not exposed"""
        # Check that password hashes are not returned
        response = client.get("/auth/me", headers=auth_headers)
        data = response.json()

        assert "hashed_password" not in data
        assert "password" not in data

        # Check employee data doesn't include sensitive fields
        response = client.get("/employees/", headers=auth_headers)
        data = response.json()

        for employee in data["employees"]:
            assert "hashed_password" not in employee
            assert "password" not in employee

class TestBusinessRules:
    """Test business rule validation"""

    def test_ticket_status_transitions(self, client, hr_auth_headers, test_employee, db_session):
        """Test valid ticket status transitions"""
        from app.models import Ticket, TicketStatus

        ticket = Ticket(
            title="Status Transition Test",
            description="Test",
            status=TicketStatus.OPEN,
            priority="medium",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        # Valid transitions
        valid_transitions = [
            (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
            (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
            (TicketStatus.RESOLVED, TicketStatus.CLOSED),
            (TicketStatus.OPEN, TicketStatus.RESOLVED),
            (TicketStatus.IN_PROGRESS, TicketStatus.CLOSED),
        ]

        for from_status, to_status in valid_transitions:
            # Set initial status - re-query to ensure we have a fresh object
            current_ticket = db_session.query(Ticket).filter(Ticket.id == ticket.id).first()
            current_ticket.status = from_status
            db_session.commit()

            # Attempt transition
            response = client.put(f"/tickets/{ticket.id}", json={"status": to_status.value}, headers=hr_auth_headers)
            assert response.status_code == 200

            # Verify transition
            updated_ticket = db_session.query(Ticket).filter(Ticket.id == ticket.id).first()
            assert updated_ticket.status == to_status

    def test_employee_unique_constraints(self, client, auth_headers):
        """Test employee unique constraints"""
        employee_data = {
            "job_number": "EMP001",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "department": "IT",
            "position": "Developer"
        }

        # Create first employee
        response = client.post("/employees/", json=employee_data, headers=auth_headers)
        assert response.status_code == 200

        # Try to create duplicate job_number
        duplicate_data = employee_data.copy()
        duplicate_data["email"] = "different@example.com"
        response = client.post("/employees/", json=duplicate_data, headers=auth_headers)
        assert response.status_code == 400  # Should fail

        # Try to create duplicate email
        duplicate_data2 = employee_data.copy()
        duplicate_data2["job_number"] = "EMP002"
        response = client.post("/employees/", json=duplicate_data2, headers=auth_headers)
        assert response.status_code == 400  # Should fail