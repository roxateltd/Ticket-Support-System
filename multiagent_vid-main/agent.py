from dotenv import load_dotenv
import os
import httpx
import json
import re

from livekit import agents, rtc
from livekit.agents import AgentServer, AgentSession, Agent, room_io
from livekit.agents.llm import function_tool, ChatContext
from livekit.plugins import (
    openai,
    noise_cancellation,
    murf
)

from generic_agent import GenericAgent

load_dotenv(".env.local")

# ========================================================================
# Helper Functions for Employee Verification and Ticket Management
# ========================================================================

async def verify_employee(job_number: str, password: str) -> dict:
    """
    Verify if the caller is a valid employee using job number and password.
    
    Args:
        job_number: Employee job number
        password: Employee password
        
    Returns:
        Dictionary with verification status and employee info
    """
    api_url = os.getenv("API_URL", "http://localhost:8000")
    api_key = os.getenv("API_KEY")
    
    headers = {
        "X-API-Key": api_key,
    }
    
    # Use form data format for auth/login
    payload = {
        "username": job_number,
        "password": password
    }
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Use the auth/login endpoint with job number as username
            response = await client.post(
                f"{api_url}/auth/login",
                data=payload,
                headers=headers
            )
            
            if response.status_code in [200, 201]:
                return {"verified": True, "data": response.json()}
            else:
                return {"verified": False, "error": "Invalid job number or password"}
    except Exception as e:
        return {"verified": False, "error": f"Verification failed: {str(e)}"}


def determine_priority_from_content(title: str, description: str) -> str:
    """
    Automatically determine ticket priority based on content keywords.
    
    Args:
        title: Ticket title
        description: Ticket description
        
    Returns:
        Priority level: 'low', 'medium', 'high', or 'urgent'
    """
    content = f"{title} {description}".lower()
    
    # Urgent keywords
    urgent_keywords = [
        r'\bcritical\b', r'\bcannot\s+work\b', r'\sdown\b', r'\screash\b', 
        r'\semergency\b', r'\burgen\b', r'\sasap\b', r'\simmediat\b',
        r'\system.*down\b', r'\not.*working\b', r'\not.*login\b',
        r'\not.*access\b', r'\blocked\b', r'\nstuck\b'
    ]
    
    # High keywords
    high_keywords = [
        r'\berror\b', r'\sbug\b', r'\nissue\b', r'\sproblem\b',
        r'\sfailing\b', r'\sfailed\b', r'\sunstable\b', r'\sglitch\b',
        r'\nbroken\b', r'\ninterrupted\b'
    ]
    
    # Check for urgent patterns
    for pattern in urgent_keywords:
        if re.search(pattern, content):
            return "urgent"
    
    # Check for high priority patterns
    for pattern in high_keywords:
        if re.search(pattern, content):
            return "high"
    
    # Check for low priority keywords
    low_keywords = [r'\nquestion\b', r'\ninquiry\b', r'\ninfo\b', r'\nfyi\b']
    for pattern in low_keywords:
        if re.search(pattern, content):
            return "low"
    
    # Default to medium
    return "medium"

async def create_ticket(
    department: str,
    employee_name: str,
    job_number: str,
    title: str,
    issue_description: str,
    priority: str = "medium"
):
    """
    Helper function to create tickets via the backend API
    
    Args:
        department: Department name (HR, Billing, Technical Support)
        employee_name: Full name of the employee
        job_number: Employee job number
        title: Ticket title
        issue_description: Detailed description of the issue
        priority: Ticket priority (low, medium, high, urgent) - auto-determined if not provided
    
    Returns:
        Dictionary with ticket data or error information
    """
    base_url = os.getenv("BASE_URL", "http://localhost:8000")
    api_url = os.getenv("API_URL", "http://localhost:8000")
    api_key = os.getenv("API_KEY")
    
    # Validate and normalize priority
    valid_priorities = ["low", "medium", "high", "urgent"]
    priority = priority.lower() if priority else "medium"
    if priority not in valid_priorities:
        priority = "medium"
    
    # Prepare request data matching the backend API schema
    # Required fields: title, description, job_number, name, department, priority
    ticket_payload = {
        "title": title,
        "description": issue_description,
        "priority": priority,
        "job_number": job_number,
        "name": employee_name,
        "department": department
    }
    
    headers = {
        "X-API-Key": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Use the /tickets/ endpoint (not /api/tickets)
            response = await client.post(
                f"{base_url}/tickets/",
                json=ticket_payload,
                headers=headers
            )
            
            if response.status_code in [200, 201]:
                response_data = response.json()
                # Ensure ticket_id field exists
                if "id" in response_data and "ticket_id" not in response_data:
                    response_data["ticket_id"] = response_data["id"]
                return response_data
            else:
                error_msg = response.text[:500] if response.text else f"HTTP {response.status_code}"
                return {"error": f"Failed to create ticket: {error_msg}"}
    except Exception as e:
        return {"error": str(e)}

class StarterAgent(GenericAgent):
    def __init__(self, chat_ctx: ChatContext = None ) -> None:
        super().__init__(
            instructions="""You are a helpful voice AI assistant. 
                            Only speak in english, Greet the user by saying my name is Tom
                            Ask the user which department they need help with:
                            - HR Department (for HR issues)
                            - Billing Department (for billing issues)
                            - Technical Support Department (for technical issues)
                            Route them to the appropriate agent based on their choice.
                            When the chatcontext is not empty say something like "Hi again, welcome back!""",
            llm=openai.realtime.RealtimeModel(voice="echo"),
            chat_ctx = chat_ctx
            )

    @function_tool
    async def call_hr_agent(self):
        """Called when the user needs help from the HR department"""
        hr_agent = HRAgent()
        return hr_agent, "Connecting you to our HR agent. They will help you create a ticket for your HR-related issue."
    
    @function_tool
    async def call_billing_agent(self):
        """Called when the user needs help from the Billing department"""
        billing_agent = BillingAgent()
        return billing_agent, "Connecting you to our Billing agent. They will help you create a ticket for your billing-related issue."
    
    @function_tool
    async def call_technical_support_agent(self):
        """Called when the user needs help from the Technical Support department"""
        tech_agent = TechnicalSupportAgent()
        return tech_agent, "Connecting you to our Technical Support agent. They will help you create a ticket for your technical issue."


class HRAgent(GenericAgent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are an HR department voice AI assistant. Only speak in English.
                            Greet the user by saying your name is Alex from the HR Department.
                            FIRST: Verify the employee's identity:
                            1. Ask for their employee job number
                            2. Ask for their password to verify they are a real employee
                            Use the verify_employee_identity tool with these credentials.
                            If verification fails, inform them that their credentials don't match our records.
                            You can still help them create a ticket, but mention that verification failed.
                            
                            AFTER VERIFICATION OR VERIFICATION ATTEMPT:
                            3. Ask for a brief title of their HR issue
                            4. Ask for a detailed description of their HR issue
                            You handle issues like: Leave requests, Benefits inquiries, Employee policies, Performance reviews, Training requests
                            
                            DO NOT ask for priority level - you will determine it automatically based on the issue description.
                            
                            Once you have title and description, use the create_hr_ticket tool.
                            After successful creation, ask if they want to talk to Tom again.
                            If they say no, use the end_conversation tool.""",
            llm=openai.realtime.RealtimeModel(voice="shimmer"),
        )
    
    @function_tool
    async def verify_employee_identity(
        self,
        job_number: str,
        password: str,
        employee_name: str
    ):
        """
        Verify employee identity using job number and password
        
        Args:
            job_number: Employee job number
            password: Employee password
            employee_name: Employee full name
            
        Returns:
            Verification result message
        """
        result = await verify_employee(job_number, password)
        
        if result["verified"]:
            # Store for later use in ticket creation
            self.verified_job_number = job_number
            self.verified_employee_name = employee_name
            self.verification_status = "verified"
            return "Great! Your identity has been verified. I'll now help you create a ticket. Please provide a title for your issue."
        else:
            # Still allow ticket creation but mark as unverified
            self.verified_job_number = job_number
            self.verified_employee_name = employee_name
            self.verification_status = "unverified"
            return f"I couldn't verify your credentials with the system. However, I can still help you create a ticket. Please note that this ticket was created without full verification. What is the title of your HR issue?"
    
    @function_tool
    async def create_hr_ticket(
        self,
        ticket_title: str,
        issue_description: str
    ):
        """
        Create an HR department ticket with employee information
        
        Args:
            ticket_title: Title of the HR issue
            issue_description: Detailed description of the HR issue
        """
        # Auto-determine priority based on description
        priority = determine_priority_from_content(ticket_title, issue_description)
        
        result = await create_ticket(
            department="HR",
            employee_name=getattr(self, 'verified_employee_name', 'Unknown'),
            job_number=getattr(self, 'verified_job_number', 'unknown'),
            title=ticket_title,
            issue_description=issue_description,
            priority=priority
        )
        
        if "error" in result:
            return f"I encountered an error creating your ticket: {result['error']}. Please try again."
        else:
            ticket_id = result.get("ticket_id") or result.get("id", "Unknown")
            verification_note = f" [Verification Status: {getattr(self, 'verification_status', 'unknown')}]"
            return f"Your HR ticket has been created successfully! Your ticket ID is {ticket_id}. Priority level: {priority.upper()}.{verification_note if getattr(self, 'verification_status', None) == 'unverified' else ''} We'll be in touch soon."
    
    @function_tool
    async def call_first_agent(self):
        """Called when the user wants to talk to Tom again"""
        chat_ctx = self.chat_ctx
        starter_agent = StarterAgent(chat_ctx=chat_ctx)
        return starter_agent, "Connecting back to Tom."


class BillingAgent(GenericAgent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a Billing department voice AI assistant. Only speak in English.
                            Greet the user by saying your name is Sarah from the Billing Department.
                            FIRST: Verify the employee's identity:
                            1. Ask for their employee job number
                            2. Ask for their password to verify they are a real employee
                            Use the verify_employee_identity tool with these credentials.
                            If verification fails, inform them that their credentials don't match our records.
                            You can still help them create a ticket, but mention that verification failed.
                            
                            AFTER VERIFICATION OR VERIFICATION ATTEMPT:
                            3. Ask for a brief title of their billing issue
                            4. Ask for a detailed description of their billing issue
                            You handle issues like: Invoice inquiries, Payment issues, Billing discrepancies, Expense reimbursements, Budget inquiries
                            
                            DO NOT ask for priority level - you will determine it automatically based on the issue description.
                            
                            Once you have title and description, use the create_billing_ticket tool.
                            After successful creation, ask if they want to talk to Tom again.
                            If they say no, use the end_conversation tool.""",
            llm=openai.realtime.RealtimeModel(voice="nova"),
        )
    
    @function_tool
    async def verify_employee_identity(
        self,
        job_number: str,
        password: str,
        employee_name: str
    ):
        """
        Verify employee identity using job number and password
        
        Args:
            job_number: Employee job number
            password: Employee password
            employee_name: Employee full name
            
        Returns:
            Verification result message
        """
        result = await verify_employee(job_number, password)
        
        if result["verified"]:
            # Store for later use in ticket creation
            self.verified_job_number = job_number
            self.verified_employee_name = employee_name
            self.verification_status = "verified"
            return "Great! Your identity has been verified. I'll now help you create a ticket. Please provide a title for your issue."
        else:
            # Still allow ticket creation but mark as unverified
            self.verified_job_number = job_number
            self.verified_employee_name = employee_name
            self.verification_status = "unverified"
            return f"I couldn't verify your credentials with the system. However, I can still help you create a ticket. Please note that this ticket was created without full verification. What is the title of your billing issue?"
    
    @function_tool
    async def create_billing_ticket(
        self,
        ticket_title: str,
        issue_description: str
    ):
        """
        Create a Billing department ticket with employee information
        
        Args:
            ticket_title: Title of the billing issue
            issue_description: Detailed description of the billing issue
        """
        # Auto-determine priority based on description
        priority = determine_priority_from_content(ticket_title, issue_description)
        
        result = await create_ticket(
            department="Billing",
            employee_name=getattr(self, 'verified_employee_name', 'Unknown'),
            job_number=getattr(self, 'verified_job_number', 'unknown'),
            title=ticket_title,
            issue_description=issue_description,
            priority=priority
        )
        
        if "error" in result:
            return f"I encountered an error creating your ticket: {result['error']}. Please try again."
        else:
            ticket_id = result.get("ticket_id") or result.get("id", "Unknown")
            verification_note = f" [Verification Status: {getattr(self, 'verification_status', 'unknown')}]"
            return f"Your Billing ticket has been created successfully! Your ticket ID is {ticket_id}. Priority level: {priority.upper()}.{verification_note if getattr(self, 'verification_status', None) == 'unverified' else ''} We'll review your issue shortly."
    
    @function_tool
    async def call_first_agent(self):
        """Called when the user wants to talk to Tom again"""
        chat_ctx = self.chat_ctx
        starter_agent = StarterAgent(chat_ctx=chat_ctx)
        return starter_agent, "Connecting back to Tom."


class TechnicalSupportAgent(GenericAgent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a Technical Support department voice AI assistant. Only speak in English.
                            Greet the user by saying your name is Mike from Technical Support.
                            FIRST: Verify the employee's identity:
                            1. Ask for their employee job number
                            2. Ask for their password to verify they are a real employee
                            Use the verify_employee_identity tool with these credentials.
                            If verification fails, inform them that their credentials don't match our records.
                            You can still help them create a ticket, but mention that verification failed.
                            
                            AFTER VERIFICATION OR VERIFICATION ATTEMPT:
                            3. Ask for a brief title of their technical issue
                            4. Ask for a detailed description of their technical issue
                            You handle issues like: Software bugs, System access problems, Hardware issues, Network connectivity, Application errors
                            
                            DO NOT ask for priority level - you will determine it automatically based on the issue description.
                            
                            Once you have title and description, use the create_technical_ticket tool.
                            After successful creation, ask if they want to talk to Tom again.
                            If they say no, use the end_conversation tool.""",
            llm=openai.realtime.RealtimeModel(voice="alloy"),
        )
    
    @function_tool
    async def verify_employee_identity(
        self,
        job_number: str,
        password: str,
        employee_name: str
    ):
        """
        Verify employee identity using job number and password
        
        Args:
            job_number: Employee job number
            password: Employee password
            employee_name: Employee full name
            
        Returns:
            Verification result message
        """
        result = await verify_employee(job_number, password)
        
        if result["verified"]:
            # Store for later use in ticket creation
            self.verified_job_number = job_number
            self.verified_employee_name = employee_name
            self.verification_status = "verified"
            return "Great! Your identity has been verified. I'll now help you create a ticket. Please provide a title for your issue."
        else:
            # Still allow ticket creation but mark as unverified
            self.verified_job_number = job_number
            self.verified_employee_name = employee_name
            self.verification_status = "unverified"
            return f"I couldn't verify your credentials with the system. However, I can still help you create a ticket. Please note that this ticket was created without full verification. What is the title of your technical issue?"
    
    @function_tool
    async def create_technical_ticket(
        self,
        ticket_title: str,
        issue_description: str
    ):
        """
        Create a Technical Support department ticket with employee information
        
        Args:
            ticket_title: Title of the technical issue
            issue_description: Detailed description of the technical issue
        """
        # Auto-determine priority based on description
        priority = determine_priority_from_content(ticket_title, issue_description)
        
        result = await create_ticket(
            department="Technical Support",
            employee_name=getattr(self, 'verified_employee_name', 'Unknown'),
            job_number=getattr(self, 'verified_job_number', 'unknown'),
            title=ticket_title,
            issue_description=issue_description,
            priority=priority
        )
        
        if "error" in result:
            return f"I encountered an error creating your ticket: {result['error']}. Please try again."
        else:
            ticket_id = result.get("ticket_id") or result.get("id", "Unknown")
            verification_note = f" [Verification Status: {getattr(self, 'verification_status', 'unknown')}]"
            return f"Your Technical Support ticket has been created successfully! Your ticket ID is {ticket_id}. Priority level: {priority.upper()}.{verification_note if getattr(self, 'verification_status', None) == 'unverified' else ''} Our technical team will assist you soon."
    
    @function_tool
    async def call_first_agent(self):
        """Called when the user wants to talk to Tom again"""
        chat_ctx = self.chat_ctx
        starter_agent = StarterAgent(chat_ctx=chat_ctx)
        return starter_agent, "Connecting back to Tom."

server = AgentServer()

@server.rtc_session()
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        
    )

    await session.start(
        room=ctx.room,
        agent=StarterAgent(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )


if __name__ == "__main__":
    agents.cli.run_app(server)