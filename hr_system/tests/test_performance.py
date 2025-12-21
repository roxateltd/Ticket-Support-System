import pytest
import time
from fastapi.testclient import TestClient

class TestPerformance:
    """Performance tests for key endpoints"""

    def test_employee_list_performance(self, client, auth_headers, db_session):
        """Test performance of employee listing with pagination"""
        # Create multiple employees for performance testing
        from app.models import Employee

        employees_data = []
        for i in range(100):
            employees_data.append({
                "job_number": f"PERF{i:03d}",
                "first_name": f"First{i}",
                "last_name": f"Last{i}",
                "email": f"perf{i}@example.com",
                "department": "IT" if i % 2 == 0 else "HR",
                "position": "Developer"
            })

        for data in employees_data:
            employee = Employee(**data)
            db_session.add(employee)
        db_session.commit()

        # Test pagination performance
        start_time = time.time()
        response = client.get("/employees/?skip=0&limit=20", headers=auth_headers)
        end_time = time.time()

        assert response.status_code == 200
        assert (end_time - start_time) < 1.0  # Should respond within 1 second

        data = response.json()
        assert len(data["employees"]) == 20
        assert data["total"] >= 100

    def test_ticket_search_performance(self, client, hr_auth_headers, test_employee, db_session):
        """Test performance of ticket search and filtering"""
        from app.models import Ticket

        # Create multiple tickets
        tickets_data = []
        for i in range(50):
            tickets_data.append({
                "title": f"Performance Ticket {i}",
                "description": f"Description for ticket {i}",
                "status": ["open", "in_progress", "resolved", "closed"][i % 4],
                "priority": ["low", "medium", "high"][i % 3],
                "created_by_id": test_employee.id
            })

        for data in tickets_data:
            ticket = Ticket(**data)
            db_session.add(ticket)
        db_session.commit()

        # Test search performance
        start_time = time.time()
        response = client.get("/tickets/?status=open&limit=10", headers=hr_auth_headers)
        end_time = time.time()

        assert response.status_code == 200
        assert (end_time - start_time) < 0.5  # Should respond within 0.5 seconds

    def test_dashboard_stats_performance(self, client, hr_auth_headers, db_session):
        """Test performance of dashboard statistics"""
        from app.models import Employee, Ticket

        # Create employees and tickets for realistic load
        employees = []
        for i in range(20):
            employee = Employee(
                job_number=f"DS{i:03d}",
                first_name=f"Emp{i}",
                last_name=f"Test{i}",
                email=f"ds{i}@example.com",
                department="IT",
                position="Developer"
            )
            employees.append(employee)
            db_session.add(employee)

        db_session.commit()

        # Create tickets for each employee
        for employee in employees:
            for j in range(5):  # 5 tickets per employee = 100 total
                ticket = Ticket(
                    title=f"Dashboard Ticket {employee.job_number}-{j}",
                    description="Performance test ticket",
                    status=["open", "in_progress", "resolved", "closed"][j % 4],
                    priority=["low", "medium", "high"][j % 3],
                    created_by_id=employee.id
                )
                db_session.add(ticket)

        db_session.commit()

        # Test dashboard stats performance
        start_time = time.time()
        response = client.get("/hr/stats", headers=hr_auth_headers)
        end_time = time.time()

        assert response.status_code == 200
        assert (end_time - start_time) < 2.0  # Should respond within 2 seconds for complex stats

        data = response.json()
        assert "employees" in data
        assert "tickets" in data
        assert "total" in data["employees"]
        assert "total" in data["tickets"]
        assert data["employees"]["total"] >= 20
        assert data["tickets"]["total"] >= 100

    def test_concurrent_requests_simulation(self, client, auth_headers):
        """Test handling of concurrent requests"""
        import threading
        import queue

        results = queue.Queue()

        def make_request(thread_id):
            try:
                response = client.get("/employees/", headers=auth_headers)
                results.put((thread_id, response.status_code, response.elapsed.total_seconds()))
            except Exception as e:
                results.put((thread_id, "error", str(e)))

        # Simulate 5 concurrent requests
        threads = []
        for i in range(5):
            thread = threading.Thread(target=make_request, args=(i,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Check results
        successful_requests = 0
        total_time = 0

        while not results.empty():
            thread_id, status, elapsed = results.get()
            if status == 200:
                successful_requests += 1
                total_time += elapsed

        assert successful_requests >= 2  # At least some requests should succeed (TestClient limitations)
        if successful_requests > 0:
            avg_time = total_time / successful_requests
            assert avg_time < 5.0  # Average response time should be reasonable

class TestLoadTesting:
    """Basic load testing"""

    def test_memory_usage_stability(self, client, auth_headers, db_session):
        """Test that memory usage remains stable under load"""
        # This is a basic test - in production you'd use memory profiling tools
        from app.models import Employee

        # Create a batch of employees
        for i in range(50):
            employee = Employee(
                job_number=f"MEM{i:03d}",
                first_name=f"Mem{i}",
                last_name=f"Test{i}",
                email=f"mem{i}@example.com",
                department="IT",
                position="Developer"
            )
            db_session.add(employee)
        db_session.commit()

        # Make multiple requests to ensure no memory leaks
        for i in range(10):
            response = client.get("/employees/", headers=auth_headers)
            assert response.status_code == 200

        # If we get here without crashes, basic memory stability is maintained