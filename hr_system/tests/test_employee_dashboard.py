import pytest

class TestEmployeeDashboard:
    """Test employee dashboard endpoints"""

    def test_get_my_profile(self, client, employee_auth_headers, test_employee):
        """Test employee viewing their own profile"""
        response = client.get("/employees/me/profile", headers=employee_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["job_number"] == test_employee.job_number
        assert data["first_name"] == test_employee.first_name
        assert data["last_name"] == test_employee.last_name
        assert data["email"] == test_employee.email

    def test_get_my_profile_no_employee_record(self, client, hr_auth_headers):
        """Test employee profile access when no employee record exists"""
        response = client.get("/employees/me/profile", headers=hr_auth_headers)

        assert response.status_code == 404
        assert "Employee profile not found" in response.json()["detail"]

    def test_get_my_dashboard(self, client, employee_auth_headers, test_employee, db_session):
        """Test employee dashboard with statistics"""
        # Create some test tickets for the employee
        from app.models import Ticket
        from datetime import datetime

        tickets_data = [
            {"title": "Ticket 1", "status": "open", "priority": "high"},
            {"title": "Ticket 2", "status": "in_progress", "priority": "medium"},
            {"title": "Ticket 3", "status": "resolved", "priority": "low"},
            {"title": "Ticket 4", "status": "closed", "priority": "high"},
        ]

        for ticket_data in tickets_data:
            ticket = Ticket(
                title=ticket_data["title"],
                description="Test description",
                status=ticket_data["status"],
                priority=ticket_data["priority"],
                created_by_id=test_employee.id
            )
            db_session.add(ticket)
        db_session.commit()

        response = client.get("/employees/me/dashboard", headers=employee_auth_headers)

        assert response.status_code == 200
        data = response.json()

        # Check profile data
        assert "profile" in data
        assert data["profile"]["job_number"] == test_employee.job_number

        # Check statistics
        assert "statistics" in data
        stats = data["statistics"]
        assert stats["total_tickets"] == 4
        assert stats["open_tickets"] == 1
        assert stats["in_progress_tickets"] == 1
        assert stats["resolved_tickets"] == 1
        assert stats["closed_tickets"] == 1

        # Check recent tickets
        assert "recent_tickets" in data
        assert len(data["recent_tickets"]) == 4

    def test_get_my_tickets(self, client, employee_auth_headers, test_employee, db_session):
        """Test employee viewing their own tickets"""
        # Create test tickets
        from app.models import Ticket

        ticket = Ticket(
            title="My Test Ticket",
            description="Test description",
            status="open",
            priority="high",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get("/employees/me/tickets", headers=employee_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "tickets" in data
        assert "total" in data
        assert data["total"] == 1
        assert len(data["tickets"]) == 1
        assert data["tickets"][0]["title"] == "My Test Ticket"

    def test_get_my_tickets_with_filters(self, client, employee_auth_headers, test_employee, db_session):
        """Test employee tickets with status filtering"""
        from app.models import Ticket

        # Create tickets with different statuses
        statuses = ["open", "in_progress", "resolved"]
        for status in statuses:
            ticket = Ticket(
                title=f"Ticket {status}",
                description="Test description",
                status=status,
                priority="medium",
                created_by_id=test_employee.id
            )
            db_session.add(ticket)
        db_session.commit()

        # Filter by status
        response = client.get("/employees/me/tickets?ticket_status=open", headers=employee_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["tickets"]) == 1
        assert data["tickets"][0]["status"] == "open"

    def test_get_my_ticket_detail(self, client, employee_auth_headers, test_employee, db_session):
        """Test employee viewing specific ticket details"""
        from app.models import Ticket

        ticket = Ticket(
            title="Specific Ticket",
            description="Detailed description",
            status="open",
            priority="high",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get(f"/employees/me/ticket/{ticket.id}", headers=employee_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Specific Ticket"
        assert data["description"] == "Detailed description"
        assert data["status"] == "open"

    def test_get_my_ticket_detail_not_owned(self, client, employee_auth_headers, db_session, test_employee):
        """Test employee cannot view tickets they don't own"""
        from app.models import Ticket
        from app.models import Employee

        # Create another employee
        other_employee = Employee(
            job_number="EMP002",
            first_name="Jane",
            last_name="Smith",
            email="jane@test.com",
            department="HR",
            position="Manager"
        )
        db_session.add(other_employee)
        db_session.commit()

        # Create ticket for other employee
        ticket = Ticket(
            title="Other Employee Ticket",
            description="Should not be accessible",
            status="open",
            priority="medium",
            created_by_id=other_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get(f"/employees/me/ticket/{ticket.id}", headers=employee_auth_headers)

        assert response.status_code == 404
        assert "Ticket not found or access denied" in response.json()["detail"]

    def test_get_my_statistics(self, client, employee_auth_headers, test_employee, db_session):
        """Test employee statistics endpoint"""
        from app.models import Ticket
        from datetime import datetime, timedelta

        # Create tickets with different statuses
        base_date = datetime.utcnow()
        tickets_data = [
            {"status": "open", "created_at": base_date},
            {"status": "in_progress", "created_at": base_date - timedelta(days=10)},
            {"status": "resolved", "created_at": base_date - timedelta(days=20)},
            {"status": "closed", "created_at": base_date - timedelta(days=30)},
            {"status": "open", "created_at": base_date - timedelta(days=40)},
        ]

        for ticket_data in tickets_data:
            ticket = Ticket(
                title="Test Ticket",
                description="Test",
                status=ticket_data["status"],
                priority="medium",
                created_by_id=test_employee.id,
                created_at=ticket_data["created_at"]
            )
            db_session.add(ticket)
        db_session.commit()

        response = client.get("/employees/me/statistics", headers=employee_auth_headers)

        assert response.status_code == 200
        data = response.json()

        # Should have status distribution
        assert "ticket_stats" in data
        # Should have monthly stats
        assert "monthly_stats" in data