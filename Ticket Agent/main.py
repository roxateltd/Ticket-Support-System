import logging
import asyncio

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

logger = logging.getLogger("agent")

load_dotenv()


class Assistant(Agent):
    def __init__(self) -> None:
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
                logger.info(f"Ticket created successfully: {ticket_id}")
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
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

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
        # See more at https://docs.livekit.io/agents/build/turns
        vad=ctx.proc.userdata["vad"],
        # allow the LLM to generate a response while waiting for the end of turn
        # See more at https://docs.livekit.io/agents/build/audio/#preemptive-generation
        preemptive_generation=True,
    )

    # To use a realtime model instead of a voice pipeline, use the following session setup instead.
    # (Note: This is for the OpenAI Realtime API. For other providers, see https://docs.livekit.io/agents/models/realtime/))
    # 1. Install livekit-agents[openai]
    # 2. Set OPENAI_API_KEY in .env.local
    # 3. Add `from livekit.plugins import openai` to the top of this file
    # 4. Use the following session setup instead of the version above
    # session = AgentSession(
    #     llm=openai.realtime.RealtimeModel(voice="marin")
    # )

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = hedra.AvatarSession(
    #   avatar_id="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/hedra
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
        agent=Assistant(),
        room=ctx.room,
    )

    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(server)
