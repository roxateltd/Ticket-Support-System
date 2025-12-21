#!/usr/bin/env python3
"""
Test script for the HR Support Ticket System
"""
import requests
import json
import subprocess
import time
import signal
import os

BASE_URL = "http://localhost:8000"

def start_server():
    """Start the FastAPI server"""
    print("Starting server...")
    env = os.environ.copy()
    env['PATH'] = f"/home/sami/Desktop/Ticket Support/HR-Support-System/hr_system/venv/bin:{env['PATH']}"
    process = subprocess.Popen(
        ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd="/home/sami/Desktop/Ticket Support/HR-Support-System/hr_system",
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)  # Wait for server to start
    return process

def stop_server(process):
    """Stop the server"""
    print("Stopping server...")
    process.terminate()
    process.wait()

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"Health check: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_login():
    """Test login with admin credentials"""
    try:
        data = {"username": "admin", "password": "admin"}
        response = requests.post(f"{BASE_URL}/auth/login", data=data, timeout=5)
        if response.status_code == 200:
            token_data = response.json()
            print(f"Login successful: {token_data['token_type']}")
            return token_data['access_token']
        else:
            print(f"Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Login failed: {e}")
        return None

def test_create_employee(token):
    """Test creating an employee"""
    headers = {"Authorization": f"Bearer {token}"}
    employee_data = {
        "job_number": "EMP001",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "department": "IT",
        "position": "Developer"
    }
    try:
        response = requests.post(f"{BASE_URL}/employees/", json=employee_data, headers=headers, timeout=5)
        if response.status_code == 200:
            employee = response.json()
            print(f"Employee created: {employee['first_name']} {employee['last_name']}")
            return employee['id']
        else:
            print(f"Employee creation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Employee creation failed: {e}")
        return None

def test_create_ticket(token, employee_id):
    """Test creating a ticket for an employee"""
    headers = {"Authorization": f"Bearer {token}"}
    ticket_data = {
        "title": "Test Ticket",
        "description": "This is a test ticket for the HR system",
        "priority": "high"
    }
    try:
        response = requests.post(f"{BASE_URL}/tickets/employee/{employee_id}", json=ticket_data, headers=headers, timeout=5)
        if response.status_code == 200:
            ticket = response.json()
            print(f"Ticket created: {ticket['title']} - Status: {ticket['status']}")
            return ticket['id']
        else:
            print(f"Ticket creation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Ticket creation failed: {e}")
        return None

def main():
    print("Testing HR Support Ticket System...")

    # Start server
    server_process = start_server()

    try:
        # Test health
        if not test_health():
            print("Health check failed, exiting...")
            return

        # Test login
        token = test_login()
        if not token:
            print("Login failed, exiting...")
            return

        # Test employee creation
        employee_id = test_create_employee(token)
        if not employee_id:
            print("Employee creation failed, exiting...")
            return

        # Test ticket creation
        ticket_id = test_create_ticket(token, employee_id)
        if ticket_id:
            print("All tests passed!")
        else:
            print("Some tests failed")

    finally:
        stop_server(server_process)

if __name__ == "__main__":
    main()