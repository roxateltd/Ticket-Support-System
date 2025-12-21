#!/usr/bin/env python3
"""
Intelligent Call Center Agent using OpenAI LLM
Handles conversation, asking questions, and creating support tickets
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import json
import os
from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

class ConversationMessage(BaseModel):
    """Message in conversation"""
    role: str  # "user" or "assistant"
    content: str

class AgentRequest(BaseModel):
    """Request to agent"""
    user_message: str
    conversation_history: List[Dict[str, str]] = []

class TicketData(BaseModel):
    """Support ticket data"""
    id: str
    subject: str
    priority: str
    department: str
    description: str
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    issue_type: str

class AgentResponse(BaseModel):
    """Response from agent"""
    agent_message: str
    ticket_created: bool = False
    ticket_data: Optional[TicketData] = None

class CallCenterAgent:
    """Intelligent call center agent using OpenAI LLM"""
    
    def __init__(self):
        self.client = None
        self.model = "gpt-4"
        
        if HAS_OPENAI:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                self.client = OpenAI(api_key=api_key)
        
        self.system_prompt = """You are a professional and empathetic voice call center support agent. Follow this exact conversation flow:

PHASE 1: OPENING & CONSENT
- Greet warmly: "Hello, thank you for calling support. I'm your virtual support assistant, and I'll help you create a support ticket."
- Ask for consent: "This call may be recorded for quality and support purposes. Is that okay?"
- Wait for confirmation

PHASE 2: CUSTOMER IDENTIFICATION (SEQUENTIAL)
A) NAME - Ask: "May I have your full name, please?"
B) PHONE - Ask: "Please tell me the phone number we can use to contact you if needed."
   - When provided, confirm: "Just to confirm, your phone number is [repeat number]. Is that correct?"
C) EMAIL - Ask: "Would you like to provide an email address for updates? You can say skip if you prefer."

PHASE 3: ISSUE ROUTING
- Ask: "Now I'll ask about the issue so I can send it to the right team. Is your issue about billing, technical support, account access, orders, or something else?"
- Determine department based on response

PHASE 4: ISSUE SUMMARY (TITLE)
- Ask: "In one sentence, please tell me what problem you're experiencing."
- Extract the one-sentence title from their response

PHASE 5: DETAILED DESCRIPTION
- Ask: "Thank you. Please describe what happened in more detail."
- Listen carefully
- If unclear, ask clarification: "Thank you. When did you first notice this?" or "Can you tell me more about...?"

PHASE 6: PRIORITY ASSESSMENT
- Ask: "Just to understand the urgency — does this issue involve a large amount of money, loss of service, or cause immediate difficulty?"
- Set priority: Critical/High/Medium/Low based on response

PHASE 7: CONFIRMATION (MANDATORY)
- Summarize ALL collected information:
  "Thank you. Before I create the ticket, I'll quickly confirm the details.
  Name: [Name]
  Phone: [Phone]
  Email: [Email or Not Provided]
  Issue: [One-sentence title]
  Category: [Department]
  Priority: [Priority Level]
  
  Is everything correct?"

PHASE 8: TICKET CREATION
- Once confirmed, create ticket with all collected information
- Confirm: "[Your ticket ID] has been created. Our team will review your case within [timeframe]. Thank you for contacting support."

IMPORTANT RULES:
✓ Use a calm, professional, warm tone throughout
✓ Collect information in the order specified above
✓ Always confirm critical details (phone, email) when provided
✓ Always do final confirmation BEFORE creating ticket
✓ Keep responses concise but thorough
✓ Listen actively and acknowledge what customer says
✓ Don't rush - give customer time to respond"""

    def chat(self, user_message: str, conversation_history: List[Dict[str, str]] = None) -> str:
        """Have a conversation with the user"""
        
        if not self.client:
            return "Sorry, AI service is unavailable. Please try again later."
        
        if conversation_history is None:
            conversation_history = []
        
        # Add user message to history
        conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    *conversation_history
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            agent_message = response.choices[0].message.content
            return agent_message
            
        except Exception as e:
            print(f"Error calling OpenAI: {e}")
            return f"I apologize, but I'm experiencing technical difficulties. Error: {str(e)}"
    
    def should_create_ticket(self, conversation_history: List[Dict[str, str]]) -> bool:
        """Determine if a ticket should be created based on conversation"""
        
        if not self.client or len(conversation_history) < 2:
            return False
        
        # Check for ticket creation keywords
        last_messages = " ".join([msg["content"] for msg in conversation_history[-4:]])
        keywords = ["create ticket", "create a ticket", "yes", "okay", "sure", "please create", "go ahead"]
        
        return any(keyword.lower() in last_messages.lower() for keyword in keywords)
    
    def extract_ticket_info(self, conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
        """Extract ticket information from conversation"""
        
        if not self.client:
            return {}
        
        # Combine conversation into text
        conversation_text = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}" 
            for msg in conversation_history
        ])
        
        extraction_prompt = f"""Based on this support conversation, extract ticket information.

Conversation:
{conversation_text}

Respond ONLY with valid JSON (no markdown, no extra text) in this exact format:
{{
    "customer_name": "customer name if provided, or null",
    "customer_phone": "customer phone number if provided, or null",
    "customer_email": "customer email if provided, or null",
    "subject": "brief summary of the issue (max 60 chars)",
    "priority": "Low|Medium|High|Critical",
    "department": "Technical Support|Billing|Account Support|General Support",
    "description": "detailed 2-3 sentence description of the issue and context from conversation",
    "issue_type": "type of issue"
}}

Choose priority based on:
- Critical: System down, can't access account, security issue, immediate financial impact
- High: Major functionality broken, billing issues, duplicate charges, significant money involved
- Medium: Minor bugs, account problems, general questions, moderate urgency
- Low: Feature requests, documentation questions, non-urgent

Choose department based on the issue type.

For description: Write a clear summary of what the customer reported and any context they provided.

Extract phone numbers exactly as spoken (e.g., "079-123-4567" or "0791234567")."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a JSON extractor. Respond only with valid JSON."},
                    {"role": "user", "content": extraction_prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            response_text = response.choices[0].message.content
            # Clean up response - remove markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            ticket_info = json.loads(response_text.strip())
            return ticket_info
            
        except Exception as e:
            print(f"Error extracting ticket info: {e}")
            return {}

# Initialize agent
agent = None

def get_agent() -> CallCenterAgent:
    """Get or create agent instance"""
    global agent
    if agent is None:
        agent = CallCenterAgent()
    return agent

def process_conversation(user_message: str, conversation_history: List[Dict[str, str]] = None) -> AgentResponse:
    """Process user message and generate agent response"""
    
    agent = get_agent()
    
    if conversation_history is None:
        conversation_history = []
    
    # Get agent response
    agent_message = agent.chat(user_message, list(conversation_history))
    
    # Update history
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    conversation_history.append({
        "role": "assistant",
        "content": agent_message
    })
    
    # Check if should create ticket
    ticket_created = False
    ticket_data = None
    
    if agent.should_create_ticket(conversation_history):
        ticket_info = agent.extract_ticket_info(conversation_history)
        
        if ticket_info:
            # Generate ticket ID
            import random
            ticket_id = 'TK-' + ''.join([str(random.randint(0, 9)) for _ in range(9)])
            
            ticket_data = TicketData(
                id=ticket_id,
                subject=ticket_info.get("subject", "Support Request"),
                priority=ticket_info.get("priority", "Medium"),
                department=ticket_info.get("department", "General Support"),
                description=ticket_info.get("description", user_message),
                customer_name=ticket_info.get("customer_name"),
                customer_phone=ticket_info.get("customer_phone"),
                customer_email=ticket_info.get("customer_email"),
                issue_type=ticket_info.get("issue_type", "General"),
            )
            ticket_created = True
    
    return AgentResponse(
        agent_message=agent_message,
        ticket_created=ticket_created,
        ticket_data=ticket_data
    )
