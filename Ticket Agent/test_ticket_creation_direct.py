#!/usr/bin/env python3
"""
Direct test of ticket creation via API
"""

import requests
import json
from config.settings import get_settings

def test_create_ticket():
    """Test creating a ticket directly via API"""
    
    settings = get_settings()
    base_url = settings.api.base_url
    
    # Ticket data
    payload = {
        "title": "Software Crash",
        "description": "My screen is blocked.",
        "priority": "high",
        "job_number": "321",
        "name": "Employee 321",
        "department": "Technical Support",
    }
    
    # Create ticket
    url = f"{base_url}/tickets/"
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    
    print(f"\n{'='*60}")
    print(f"Testing Ticket Creation")
    print(f"{'='*60}")
    print(f"\nURL: {url}")
    print(f"Headers: {json.dumps(headers, indent=2)}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        response_data = response.json()
        print(f"Response Body: {json.dumps(response_data, indent=2)}")
        
        if response.status_code == 200:
            ticket_id = response_data.get("id") or response_data.get("ticket_id")
            print(f"\n✅ SUCCESS! Ticket created with ID: {ticket_id}")
            return True
        else:
            print(f"\n❌ FAILED! Status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    test_create_ticket()
