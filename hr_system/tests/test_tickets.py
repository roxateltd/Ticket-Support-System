import pytest
import uuid

class TestTicketEndpoints:
    """Test ticket management endpoints"""

    def test_create_ticket_for_employee(self, client, hr_auth_headers, test_employee):
        """Test creating ticket for an employee"""
        employee_id = str(test_employee.id)  # Store ID before API call
        ticket_data = {
            "title": "Network Issue",
            "description": "Cannot connect to company WiFi",
            "priority": "high"
        }

        response = client.post(f"/tickets/employee/{employee_id}", json=ticket_data, headers=hr_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Network Issue"
        assert data["description"] == "Cannot connect to company WiFi"
        assert data["priority"] == "high"
        assert data["status"] == "open"  # Default status
        assert data["created_by_id"] == employee_id

    def test_create_ticket_employee_denied(self, client, employee_auth_headers, test_employee):
        """Test that employees cannot create tickets for others"""
        ticket_data = {
            "title": "Test Ticket",
            "description": "Test description",
            "priority": "medium"
        }

        response = client.post(f"/tickets/employee/{test_employee.id}", json=ticket_data, headers=employee_auth_headers)

        assert response.status_code == 403  # Forbidden

    def test_get_tickets_hr(self, client, hr_auth_headers, test_employee, db_session):
        """Test HR viewing all tickets"""
        from app.models import Ticket

        # Create test ticket
        ticket = Ticket(
            title="Test Ticket",
            description="Test description",
            status="open",
            priority="medium",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get("/tickets/", headers=hr_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "tickets" in data
        assert "total" in data
        assert len(data["tickets"]) >= 1

    def test_get_tickets_with_filters(self, client, hr_auth_headers, test_employee, db_session):
        """Test ticket filtering"""
        from app.models import Ticket

        # Create tickets with different statuses
        tickets_data = [
            {"title": "Open Ticket", "status": "open", "priority": "high"},
            {"title": "Progress Ticket", "status": "in_progress", "priority": "medium"},
            {"title": "Resolved Ticket", "status": "resolved", "priority": "low"},
        ]

        for ticket_data in tickets_data:
            ticket = Ticket(
                title=ticket_data["title"],
                description="Test",
                status=ticket_data["status"],
                priority=ticket_data["priority"],
                created_by_id=test_employee.id
            )
            db_session.add(ticket)
        db_session.commit()

        # Filter by status
        response = client.get("/tickets/?status=open", headers=hr_auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert all(t["status"] == "open" for t in data["tickets"])

        # Filter by priority
        response = client.get("/tickets/?priority=high", headers=hr_auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert all(t["priority"] == "high" for t in data["tickets"])

    def test_update_ticket_status(self, client, hr_auth_headers, test_employee, db_session):
        """Test updating ticket status"""
        from app.models import Ticket

        ticket = Ticket(
            title="Status Update Test",
            description="Test",
            status="open",
            priority="medium",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        update_data = {"status": "in_progress"}

        response = client.put(f"/tickets/{ticket.id}", json=update_data, headers=hr_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "in_progress"

    def test_update_ticket_invalid_status(self, client, hr_auth_headers, test_employee, db_session):
        """Test updating ticket with invalid status"""
        from app.models import Ticket

        ticket = Ticket(
            title="Invalid Status Test",
            description="Test",
            status="open",
            priority="medium",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        update_data = {"status": "invalid_status"}

        response = client.put(f"/tickets/{ticket.id}", json=update_data, headers=hr_auth_headers)

        assert response.status_code == 422
        errors = response.json()
        assert "detail" in errors
        assert len(errors["detail"]) > 0
        assert "status" in str(errors["detail"][0])  # Pydantic validation error mentions the field

    def test_update_ticket_employee_denied(self, client, employee_auth_headers, test_employee, db_session):
        """Test that employees cannot update tickets"""
        from app.models import Ticket

        ticket = Ticket(
            title="Employee Update Test",
            description="Test",
            status="open",
            priority="medium",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        update_data = {"status": "in_progress"}

        response = client.put(f"/tickets/{ticket.id}", json=update_data, headers=employee_auth_headers)

        assert response.status_code == 403  # Forbidden

    def test_delete_ticket(self, client, hr_auth_headers, test_employee, db_session):
        """Test soft deleting ticket"""
        from app.models import Ticket

        ticket = Ticket(
            title="Delete Test",
            description="Test",
            status="open",
            priority="medium",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()
        ticket_id = str(ticket.id)  # Store ID before API call

        response = client.delete(f"/tickets/{ticket_id}", headers=hr_auth_headers)

        assert response.status_code == 200
        assert "Ticket deleted successfully" in response.json()["message"]

        # Verify ticket is soft deleted
        response = client.get(f"/tickets/{ticket_id}", headers=hr_auth_headers)
        assert response.status_code == 404

    def test_get_ticket_detail(self, client, hr_auth_headers, test_employee, db_session):
        """Test getting ticket details"""
        from app.models import Ticket

        ticket = Ticket(
            title="Detail Test",
            description="Detailed description",
            status="open",
            priority="high",
            created_by_id=test_employee.id
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get(f"/tickets/{ticket.id}", headers=hr_auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Detail Test"
        assert data["description"] == "Detailed description"
        assert data["status"] == "open"
        assert data["priority"] == "high"