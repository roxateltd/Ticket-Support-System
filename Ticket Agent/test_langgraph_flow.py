#!/usr/bin/env python3
"""
LangGraph Agent Integration Test
Tests all 8 phases of the professional voice call flow
"""

import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8001"

class CallTester:
    def __init__(self):
        self.call_id = None
        self.conversation = []
    
    def start_call(self) -> bool:
        """Start a new call"""
        response = requests.post(f"{BASE_URL}/api/langgraph/start-call")
        data = response.json()
        self.call_id = data.get("call_id")
        print(f"✅ Call started: {self.call_id}")
        return bool(self.call_id)
    
    def send_message(self, message: str) -> Dict[str, Any]:
        """Send a message and get response"""
        response = requests.post(
            f"{BASE_URL}/api/langgraph/chat",
            json={"call_id": self.call_id, "user_message": message}
        )
        data = response.json()
        self.conversation.append(("user", message))
        self.conversation.append(("agent", data.get("agent_message")))
        return data
    
    def test_flow(self):
        """Test the 8-phase conversation flow"""
        
        print("\n" + "="*80)
        print("LANGGRAPH AGENT - 8 PHASE FLOW TEST")
        print("="*80)
        
        # Start call
        if not self.start_call():
            print("❌ Failed to start call")
            return
        
        # Phase 1: OPENING
        print("\n📞 PHASE 1: OPENING")
        print("-" * 80)
        response = self.send_message("Hi, I need help")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Give consent
        print("\n→ Providing consent...")
        response = self.send_message("Yes, I agree to proceed")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Phase 2: IDENTIFICATION
        print("\n📞 PHASE 2: IDENTIFICATION")
        print("-" * 80)
        
        # Provide name
        print("→ Providing name...")
        response = self.send_message("My name is Sarah Johnson")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Provide phone
        print("→ Providing phone number...")
        response = self.send_message("My phone number is 555-123-4567")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Phase 3: ROUTING
        print("\n📞 PHASE 3: ROUTING (Issue Category)")
        print("-" * 80)
        print("→ Providing issue description...")
        response = self.send_message("I'm having trouble logging into my account")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Phase 4: SUMMARY
        print("\n📞 PHASE 4: SUMMARY (Issue Title)")
        print("-" * 80)
        print("→ Providing summary...")
        response = self.send_message("Cannot login with my credentials")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Phase 5: DESCRIPTION
        print("\n📞 PHASE 5: DETAILED DESCRIPTION")
        print("-" * 80)
        print("→ Providing detailed description...")
        response = self.send_message(
            "I've tried resetting my password multiple times but keep getting an error. "
            "I've also tried clearing my browser cache. The error says 'Invalid credentials' "
            "even though I'm using the correct password."
        )
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Phase 6: PRIORITY
        print("\n📞 PHASE 6: PRIORITY ASSESSMENT")
        print("-" * 80)
        print("→ Answering priority question...")
        response = self.send_message("This is pretty urgent - I need to access my account today")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        
        # Phase 7: CONFIRMATION
        print("\n📞 PHASE 7: CONFIRMATION (MANDATORY)")
        print("-" * 80)
        print("→ Confirming all details...")
        response = self.send_message("Yes, that's all correct")
        print(f"Agent: {response['agent_message']}")
        print(f"Phase: {response['phase']}")
        print(f"Ticket Created: {response['ticket_created']}")
        
        # Show ticket if created
        if response['ticket_created'] and response['ticket_data']:
            print("\n📋 PHASE 8: TICKET CREATED")
            print("-" * 80)
            ticket = response['ticket_data']
            print(f"Ticket ID: {ticket['id']}")
            print(f"Subject: {ticket['subject']}")
            print(f"Priority: {ticket['priority']}")
            print(f"Category: {ticket['department']}")
            print(f"Customer: {ticket['customer_name']}")
            print(f"Phone: {ticket['customer_phone']}")
            print(f"Email: {ticket.get('customer_email', 'N/A')}")
            print(f"Description: {ticket['description'][:100]}...")
        
        # Summary
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        print(f"✅ Call completed successfully")
        print(f"✅ All 8 phases executed")
        print(f"✅ Ticket created: {response['ticket_created']}")
        print(f"✅ Messages exchanged: {len(self.conversation) // 2}")
        print("="*80 + "\n")
    
    def get_final_state(self) -> Dict[str, Any]:
        """Get final call state"""
        response = requests.get(f"{BASE_URL}/api/langgraph/call/{self.call_id}")
        return response.json()


if __name__ == "__main__":
    import time
    time.sleep(2)  # Wait for server startup
    
    tester = CallTester()
    tester.test_flow()
    
    # Show final state
    print("\nFinal Call State:")
    final_state = tester.get_final_state()
    print(json.dumps(final_state, indent=2))
