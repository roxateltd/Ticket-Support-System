import logging
import asyncio
from datetime import datetime

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    cli,
    inference,
    room_io,
    function_tool,
    RunContext,
)
from livekit.plugins import silero, soniox, elevenlabs
from agent.database import get_ticket_database
from agent.call_logger import get_call_logger
from agent.models import CallStatus

logger = logging.getLogger("agent")

load_dotenv()


class CallTracker:
    """Tracks call metadata during the session"""
    
    def __init__(self):
        self.call_id = None
        self.start_time = None
        self.end_time = None
        self.caller_name = None
        self.caller_job_number = None
        self.transcript_parts = []
        self.ticket_id = None
        self.call_status = CallStatus.COMPLETED
    
    def get_duration_seconds(self):
        """Calculate call duration"""
        if self.start_time and self.end_time:
            return int((self.end_time - self.start_time).total_seconds())
        return 0
    
    def add_transcript_part(self, speaker: str, text: str):
        """Add a line to the transcript"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.transcript_parts.append(f"[{timestamp}] {speaker}: {text}")
    
    def get_full_transcript(self):
        """Get the complete transcript"""
        return "\n".join(self.transcript_parts)


class Assistant(Agent):
    def __init__(self, call_tracker: CallTracker) -> None:
        super().__init__(
            instructions="""You are an HR Ticket Creator assistant. Your job is to help employees create HR tickets by collecting the following information in this exact order:

1. Job Number - Ask the user for their job/employee number
2. Password - Ask for their password to verify identity
3. Department - Ask which department the issue is related to
4. Title - Ask for the ticket title (short summary of the issue)
5. Description - Ask for a small description of the issue (what happened)

After collecting all five pieces of information, analyze the ticket and automatically assign a priority level:
- LOW: For minor issues, non-urgent requests, general inquiries
- MEDIUM: For important issues that need attention but can wait a day
- HIGH: For urgent issues, system outages, critical problems affecting work

Then confirm all details with the user including the priority level you assigned. Once confirmed, use the create_ticket_in_database function to save the ticket.

Keep your responses brief, natural, and professional. Speak in simple language suitable for voice conversation.
No complex formatting, asterisks, emojis, or symbols. Be clear and direct.""",
        )
        self.call_tracker = call_tracker

    @function_tool
    async def create_ticket_in_database(
        self,
        context: RunContext,
        job_number: str,
        password: str,
        department: str,
        title: str,
        description: str,
        priority: str,
    ) -> str:
        """Create and save a ticket to the HR system database.
        
        Call this function once you have collected all ticket information from the user.
        
        Args:
            job_number: Employee job/employee number
            password: Employee password for verification
            department: Department related to the ticket
            title: Short ticket title (summary of issue)
            description: Detailed description of the issue
            priority: Priority level (low, medium, or high)
        
        Returns:
            Success message with ticket ID or error message
        """
        try:
            logger.info(f"Ticket creation requested for employee {job_number} in {department} department")
            
            # Track job number for call logging
            self.call_tracker.caller_job_number = job_number
            
            db = get_ticket_database()
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: db.save_ticket(
                    job_number=job_number,
                    password=password,
                    department=department,
                    title=title,
                    description=description,
                    priority=priority,
                )
            )
            
            if result:
                ticket_id = result.get("id") or result.get("ticket_id") or result.get("reference_number", "unknown")
                self.call_tracker.ticket_id = ticket_id
                logger.info(f"✓ Ticket created successfully: {ticket_id}")
                logger.info(f"✓ Ticket ID LINKED to call tracker for session: {self.call_tracker.call_id}")
                return f"Perfect! Your ticket has been created successfully. Your ticket ID is {ticket_id}. We will address your {priority} priority issue in the {department} department. You will receive updates on your ticket."
            else:
                logger.error("Failed to create ticket - empty response from database")
                return "I apologize, but there was an error creating your ticket. Please try again later or contact HR directly at extension 5000."
                
        except Exception as e:
            logger.error(f"Error creating ticket: {str(e)}", exc_info=True)
            error_msg = str(e).lower()
            
            # Specific error handling
            if "not found" in error_msg or "employee" in error_msg:
                return "The employee with that job number was not found in the system. Please verify your job number and try again, or contact HR for assistance."
            elif "connection refused" in error_msg or "refused" in error_msg:
                return "I cannot connect to the HR system. The service may be temporarily unavailable. Please try again in a few moments."
            elif "timeout" in error_msg or "connection" in error_msg:
                return "The HR system is not responding. Please try again later."
            elif "401" in error_msg or "authentication" in error_msg or "invalid credentials" in error_msg:
                return "There was an authentication issue with the HR system. Please contact HR support."
            elif "422" in error_msg or "validation" in error_msg:
                return "There was a validation error with your ticket data. Please try again with different information or contact HR for help."
            elif "500" in error_msg or "internal server error" in error_msg:
                return "The HR system encountered an internal error while creating your ticket. Please contact HR support or try again later."
            else:
                logger.error(f"Unexpected error: {str(e)}")
                return "An unexpected error occurred while creating your ticket. Please contact HR directly for assistance."


server = AgentServer()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session()
async def my_agent(ctx: JobContext):
    # Logging setup
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # Initialize call tracker
    call_tracker = CallTracker()
    call_tracker.call_id = ctx.job.id
    call_tracker.start_time = datetime.now()
    logger.info(f"Call started: {call_tracker.call_id}")

    try:
        # Set up a voice AI pipeline using OpenAI, ElevenLabs, Soniox, and the LiveKit turn detector
        session = AgentSession(
            # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
            # Using Soniox for STT with Arabic and English support
            stt=soniox.STT(
                params=soniox.STTOptions(language_hints=["ar", "en"])
            ),
            # A Large Language Model (LLM) is your agent's brain, processing user input and generating a response
            # Using OpenAI GPT-4 for the brain
            llm=inference.LLM(model="openai/gpt-4o-mini"),
            # Text-to-speech (TTS) is your agent's voice, turning the LLM's text into speech that the user can hear
            # Using ElevenLabs for TTS
            tts=elevenlabs.TTS(voice_id="gFqEbrURNHZpUOmMsx2f"),
            # VAD and turn detection are used to determine when the user is speaking and when the agent should respond
            vad=ctx.proc.userdata["vad"],
            # allow the LLM to generate a response while waiting for the end of turn
            preemptive_generation=True,
        )

        # Start the session, which initializes the voice pipeline and warms up the models
        await session.start(
            agent=Assistant(call_tracker),
            room=ctx.room,
        )

        # Join the room and connect to the user
        await ctx.connect()

    finally:
        # Call ended - log the call record
        call_tracker.end_time = datetime.now()
        logger.info(f"Call ended: {call_tracker.call_id}, Duration: {call_tracker.get_duration_seconds()}s")
        logger.info(f"Call Tracker - Name: {call_tracker.caller_name}, Job: {call_tracker.caller_job_number}, Ticket: {call_tracker.ticket_id}, Status: {call_tracker.call_status}")
        
        # Save call record to database
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: _save_call_record(call_tracker)
            )
        except Exception as e:
            logger.error(f"Error saving call record: {str(e)}", exc_info=True)


def _save_call_record(call_tracker: CallTracker):
    """Save call record to database (blocking function for executor)"""
    try:
        logger.info(f"=== SAVING CALL RECORD START ===")
        call_logger = get_call_logger()
        
        # Default caller name if not set
        caller_name = call_tracker.caller_name or f"Employee {call_tracker.caller_job_number or 'Unknown'}"
        caller_job_number = call_tracker.caller_job_number or "UNKNOWN"
        
        logger.info(f"Saving call record for: {caller_name} ({caller_job_number})")
        logger.info(f"  Call ID: {call_tracker.call_id}")
        logger.info(f"  Ticket ID: {call_tracker.ticket_id}")
        logger.info(f"  Status: {call_tracker.call_status}")
        logger.info(f"  Duration: {call_tracker.get_duration_seconds()}s")
        
        # Create and save call log
        response = call_logger.create_call_log(
            caller_name=caller_name,
            caller_job_number=caller_job_number,
            transcript=call_tracker.get_full_transcript() or "No transcript recorded",
            ticket_id=call_tracker.ticket_id,
            duration_seconds=call_tracker.get_duration_seconds(),
            status=call_tracker.call_status,
            metadata={
                "call_id": call_tracker.call_id,
                "start_time": call_tracker.start_time.isoformat() if call_tracker.start_time else None,
                "end_time": call_tracker.end_time.isoformat() if call_tracker.end_time else None,
            }
        )
        
        if response:
            logger.info(f"✓ Call record saved successfully: {response.call_id}")
        else:
            logger.warning(f"✗ Failed to save call record for {caller_name}")
        logger.info(f"=== SAVING CALL RECORD END ===")
            
    except Exception as e:
        logger.error(f"✗ Exception in _save_call_record: {str(e)}", exc_info=True)


if __name__ == "__main__":
    cli.run_app(server)
