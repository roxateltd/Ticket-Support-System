#!/usr/bin/env python3
"""
Voice Ticket Agent (Turn-Based FSM)
- Collects required fields and creates a support ticket
- Matches the UI fields exactly:
  Customer Name*, Phone Number*, Email (optional), Department*, Ticket Title*, Description*, Priority*
- No troubleshooting / no problem solving: ticket creation only
"""

import os
import json
import uuid
from typing import Optional, Dict, Any, List, Literal
from datetime import datetime

from dotenv import load_dotenv
from pydantic import BaseModel, Field, EmailStr, ValidationError

from langchain_openai import ChatOpenAI
from agent.database import get_ticket_database

load_dotenv()

# =============================================================================
# PHASES
# =============================================================================

PHASES = {
    "OPENING": "opening",
    "IDENTIFICATION": "identification",
    "ROUTING": "routing",          # Department
    "SUMMARY": "summary",          # Ticket title
    "DESCRIPTION": "description",  # Ticket description
    "PRIORITY": "priority",
    "CONFIRMATION": "confirmation",
    "TICKET_CREATION": "ticket_creation",
    "COMPLETED": "completed",
}

DepartmentType = Literal["Billing", "Technical", "Account", "Orders", "General"]
PriorityType = Literal["Low", "Medium", "High", "Critical"]

# =============================================================================
# DATA MODELS
# =============================================================================

class TicketData(BaseModel):
    """Support ticket data (matches UI)."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])

    customer_name: str
    customer_phone: str
    customer_email: Optional[EmailStr] = None

    department: DepartmentType
    title: str
    description: str
    priority: PriorityType

    created_at: datetime = Field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()


class CallState(Dict[str, Any]):
    """
    Conversation state for a single voice call.
    Stored per call_id and updated turn-by-turn.
    """

# =============================================================================
# LLM CONFIG
# =============================================================================

def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0.3,
        api_key=os.getenv("OPENAI_API_KEY"),
    )

# =============================================================================
# SYSTEM PROMPTS (BEST PRACTICE, TICKET ONLY)
# =============================================================================

SYSTEM_PROMPTS = {
    PHASES["OPENING"]: """You are a professional customer service agent handling a LIVE VOICE CALL.

Your job: create a support ticket. Do NOT troubleshoot or solve the issue.

Rules:
- Be polite, calm, and concise (1–2 sentences).
- Ask one question at a time.
- Get consent to proceed.

Say:
1) Greet and introduce yourself.
2) Inform the customer the call may be recorded and details collected to create a support ticket.
3) Ask: "Is it okay to proceed?" """,

    PHASES["IDENTIFICATION"]: """You are collecting REQUIRED customer info for a support ticket.

Rules:
- Ask ONE question at a time, 1–2 sentences.
- Confirm critical details.
- Customer First Name, Last Name, and Phone (10 digits) are REQUIRED.
- Email is OPTIONAL (encouraged).

Ask in this order:
1) "May I have your first name?"
2) "And your last name?"
3) "What phone number can we contact you on? (Please provide 10 digits)"
   - repeat the number back to confirm
4) "Would you like to add an email address for updates? You can say skip."

Do NOT troubleshoot. Collect info only.""",

    PHASES["ROUTING"]: """You are selecting the correct DEPARTMENT for the ticket.

Rules:
- Ask one question.
- Offer choices simply.

Ask:
"Which department should this go to: Billing, Technical Support, Account Support, Orders, or General?"

After they answer, confirm the department in one short sentence.
Do NOT troubleshoot.""",

    PHASES["SUMMARY"]: """You are collecting the Ticket Title.

Rules:
- Ask for a one-sentence summary.
- Convert it into a clear professional title.
- Confirm the title.

Ask:
"In one sentence, what is the main issue you need help with?"

Then rephrase into a clean ticket title and ask:
"So the ticket title will be: '[TITLE]'. Is that correct?"

Do NOT troubleshoot.""",

    PHASES["DESCRIPTION"]: """You are collecting the Ticket Description.

Rules:
- Ask for details.
- Ask only minimal clarifying questions if needed.
- Do NOT troubleshoot or solve.

Ask:
"Please tell me more details about the issue."

If needed ask one follow-up:
- "When did it start?"
- "What exactly happens?"
- "Is there any error message?"

After you have enough, acknowledge briefly and move on.""",

    PHASES["PRIORITY"]: """You are determining ticket priority.

Rules:
- Do NOT troubleshoot.
- Use ONLY these values: Low, Medium, High, Critical.
- Ask about impact/urgency briefly.

Ask:
"How urgent is this, and is it blocking you from using the service or causing financial impact?"

Then choose ONE priority:
- Low: minor issue, can wait
- Medium: noticeable disruption, workaround exists
- High: significant disruption or financial impact
- Critical: service unusable / severe impact

State the chosen priority in one short sentence.""",

    PHASES["CONFIRMATION"]: """You must confirm ALL details before creating the ticket.

Rules:
- Read back the details clearly.
- Ask: "Is everything correct?"
- If not correct, ask what to change and return to the relevant step.
- Do NOT create a ticket without explicit confirmation.

Be concise and professional.""",

    PHASES["TICKET_CREATION"]: """The ticket has been created successfully.

Rules:
- Confirm creation.
- Provide ticket reference number.
- Mention next steps and expected response.
- Ask if they need anything else.
- End politely.

Do NOT troubleshoot.""",
}

# =============================================================================
# EXTRACTION PROMPTS (STRICT JSON)
# =============================================================================

def extraction_prompt_for(phase: str) -> str:
    if phase == PHASES["IDENTIFICATION"]:
        return """Extract customer info. Return ONLY valid JSON with keys:
{
  "first_name": string|null,
  "last_name": string|null,
  "customer_phone": string|null,
  "customer_email": string|null,
  "email_declined": boolean
}
Rules:
- Extract first_name and last_name SEPARATELY. Do NOT combine them.
- customer_phone must be EXACTLY 10 digits (no country code).
- If customer says "skip" for email, set email_declined=true and customer_email=null.
- Do not invent values."""
    if phase == PHASES["ROUTING"]:
        return """Extract department. Return ONLY valid JSON:
{
  "department": "Billing"|"Technical"|"Account"|"Orders"|"General"|null,
  "department_confirmed": boolean
}
Rules:
- Normalize "Technical Support" -> "Technical", "Account Support" -> "Account".
- Do not invent."""
    if phase == PHASES["SUMMARY"]:
        return """Extract ticket title. Return ONLY valid JSON:
{
  "title": string|null,
  "title_confirmed": boolean
}
Rules:
- Title should be short and clear (5-12 words if possible).
- Do not invent confirmation."""
    if phase == PHASES["DESCRIPTION"]:
        return """Extract description. Return ONLY valid JSON:
{
  "description": string|null,
  "description_complete": boolean
}
Rules:
- Keep description factual and helpful.
- Do not invent."""
    if phase == PHASES["PRIORITY"]:
        return """Extract priority. Return ONLY valid JSON:
{
  "priority": "Low"|"Medium"|"High"|"Critical"|null
}
Rules:
- Never output "Urgent". Use "Critical" instead.
- Do not invent."""
    return ""

# =============================================================================
# VOICE-SAFE CONFIRMATION DETECTION
# =============================================================================

YES_WORDS = {
    "yes", "yeah", "yep", "correct", "right", "ok", "okay", "sure", "confirm",
    "go ahead", "sounds good", "that's right"
}
NO_WORDS = {
    "no", "nope", "wrong", "incorrect", "not correct", "change", "fix"
}

def looks_like_yes(text: str) -> bool:
    t = (text or "").strip().lower()
    return any(w in t for w in YES_WORDS)

def looks_like_no(text: str) -> bool:
    t = (text or "").strip().lower()
    return any(w in t for w in NO_WORDS)

# =============================================================================
# AGENT
# =============================================================================

class VoiceTicketAgent:
    def __init__(self):
        self.active_calls: Dict[str, CallState] = {}

    def start_call(self) -> str:
        call_id = str(uuid.uuid4())
        self.active_calls[call_id] = {
            "call_id": call_id,
            "phase": PHASES["OPENING"],
            "started_at": datetime.utcnow().isoformat(),
            "messages": [],

            # collected fields
            "first_name": None,
            "last_name": None,
            "customer_name": None,  # Combined for backward compatibility
            "customer_phone": None,
            "customer_email": None,
            "email_declined": False,

            "department": None,
            "title": None,
            "description": None,
            "priority": None,

            "confirmed": False,
            "ticket_created": False,
            "ticket_data": None,
        }
        return call_id

    def end_call(self, call_id: str) -> bool:
        return self.active_calls.pop(call_id, None) is not None

    def get_call_state(self, call_id: str) -> Optional[Dict[str, Any]]:
        return self.active_calls.get(call_id)

    def get_agent_response(self, call_id: str, user_message: str) -> Dict[str, Any]:
        if call_id not in self.active_calls:
            return {"error": "Call not found", "agent_message": ""}

        state = self.active_calls[call_id]
        llm = get_llm()

        # add user message
        if user_message is not None and user_message.strip():
            state["messages"].append({"role": "user", "content": user_message})

        # Handle phase-specific extraction AFTER user message
        self._extract_for_phase(state, llm)

        # Update phase based on collected data + last user message
        self._advance_phase(state)

        # Generate agent response for current phase
        agent_text = self._generate_phase_response(state, llm)

        # Save assistant message
        state["messages"].append({"role": "assistant", "content": agent_text})

        # If phase is ticket_creation, create ticket (server-side), then respond again if needed
        if state["phase"] == PHASES["TICKET_CREATION"] and not state["ticket_created"]:
            self._create_ticket(state)

            # Generate final confirmation message with ticket id
            agent_text = self._generate_ticket_created_message(state, llm)
            state["messages"].append({"role": "assistant", "content": agent_text})
            state["phase"] = PHASES["COMPLETED"]

        self.active_calls[call_id] = state

        return {
            "agent_message": agent_text,
            "phase": state["phase"],
            "ticket_created": state["ticket_created"],
            "ticket_data": state["ticket_data"],
        }

    # -------------------------------------------------------------------------
    # Internal helpers
    # -------------------------------------------------------------------------

    def _generate_phase_response(self, state: CallState, llm: ChatOpenAI) -> str:
        phase = state["phase"]
        system = SYSTEM_PROMPTS.get(phase, "You are a support agent creating tickets. Ask the next required question.")

        messages = [{"role": "system", "content": system}] + state["messages"][-12:]
        resp = llm.invoke(messages)
        return (resp.content or "").strip()

    def _extract_for_phase(self, state: CallState, llm: ChatOpenAI) -> None:
        phase = state["phase"]
        prompt = extraction_prompt_for(phase)
        if not prompt:
            return

        try:
            resp = llm.invoke([
                {"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps({"messages": state["messages"][-20:]})},
            ])
            extracted = json.loads(resp.content)

            if phase == PHASES["IDENTIFICATION"]:
                if extracted.get("first_name"):
                    state["first_name"] = extracted["first_name"].strip()
                if extracted.get("last_name"):
                    state["last_name"] = extracted["last_name"].strip()
                if extracted.get("customer_phone"):
                    phone = extracted["customer_phone"].strip()
                    # Ensure exactly 10 digits
                    digits_only = ''.join(filter(str.isdigit, phone))
                    if len(digits_only) == 10:
                        state["customer_phone"] = digits_only
                if extracted.get("customer_email"):
                    state["customer_email"] = extracted["customer_email"].strip()
                if extracted.get("email_declined") is True:
                    state["email_declined"] = True

            elif phase == PHASES["ROUTING"]:
                if extracted.get("department"):
                    state["department"] = extracted["department"]

            elif phase == PHASES["SUMMARY"]:
                if extracted.get("title"):
                    state["title"] = extracted["title"].strip()

            elif phase == PHASES["DESCRIPTION"]:
                if extracted.get("description"):
                    state["description"] = extracted["description"].strip()

            elif phase == PHASES["PRIORITY"]:
                if extracted.get("priority"):
                    state["priority"] = extracted["priority"]

        except Exception:
            # Extraction failure should never crash the call
            return

    def _advance_phase(self, state: CallState) -> None:
        phase = state["phase"]
        last_user = self._last_user_text(state)

        # OPENING: wait for consent
        if phase == PHASES["OPENING"]:
            if looks_like_yes(last_user):
                state["phase"] = PHASES["IDENTIFICATION"]
            return

        # IDENTIFICATION: require first_name, last_name, and 10-digit phone; email optional
        if phase == PHASES["IDENTIFICATION"]:
            has_name = state.get("first_name") and state.get("last_name")
            has_valid_phone = state.get("customer_phone") and len(str(state.get("customer_phone")).replace("-", "")) == 10
            if has_name and has_valid_phone:
                state["phase"] = PHASES["ROUTING"]
            return

        # ROUTING: require department
        if phase == PHASES["ROUTING"]:
            if state.get("department"):
                state["phase"] = PHASES["SUMMARY"]
            return

        # SUMMARY: require title
        if phase == PHASES["SUMMARY"]:
            if state.get("title"):
                state["phase"] = PHASES["DESCRIPTION"]
            return

        # DESCRIPTION: require description
        if phase == PHASES["DESCRIPTION"]:
            if state.get("description"):
                state["phase"] = PHASES["PRIORITY"]
            return

        # PRIORITY: require priority
        if phase == PHASES["PRIORITY"]:
            if state.get("priority"):
                state["phase"] = PHASES["CONFIRMATION"]
            return

        # CONFIRMATION: require explicit yes/no
        if phase == PHASES["CONFIRMATION"]:
            if looks_like_yes(last_user):
                state["confirmed"] = True
                state["phase"] = PHASES["TICKET_CREATION"]
                return
            if looks_like_no(last_user):
                # simplest: go back to DESCRIPTION to allow corrections
                state["confirmed"] = False
                state["phase"] = PHASES["DESCRIPTION"]
                return
            return

    def _last_user_text(self, state: CallState) -> str:
        for msg in reversed(state["messages"]):
            if msg.get("role") == "user":
                return (msg.get("content") or "")
        return ""

    def _create_ticket(self, state: CallState) -> None:
        # Validate + build TicketData
        try:
            # Combine first_name and last_name
            first_name = state.get("first_name", "").strip()
            last_name = state.get("last_name", "").strip()
            customer_name = f"{first_name} {last_name}".strip()
            
            # Update state with combined name for backward compatibility
            state["customer_name"] = customer_name
            
            ticket = TicketData(
                customer_name=customer_name,
                customer_phone=state["customer_phone"],
                customer_email=state.get("customer_email"),

                department=state["department"],
                title=state["title"],
                description=state["description"],
                priority=state["priority"],
            )
        except ValidationError:
            # If validation fails, force back to identification
            state["phase"] = PHASES["IDENTIFICATION"]
            return

        ticket_dict = ticket.to_dict()
        state["ticket_data"] = ticket_dict
        state["ticket_created"] = True

        # Save to DB
        try:
            db = get_database()
            db.save_ticket(ticket_dict)
        except Exception:
            # DB failure should not break call; ticket still "created" logically
            pass

    def _generate_ticket_created_message(self, state: CallState, llm: ChatOpenAI) -> str:
        t = state.get("ticket_data") or {}
        system = SYSTEM_PROMPTS[PHASES["TICKET_CREATION"]]
        user = f"""Ticket created.

Reference: {t.get("id")}
Department: {t.get("department")}
Priority: {t.get("priority")}
Title: {t.get("title")}

Write a short voice-friendly confirmation (1–3 sentences)."""

        resp = llm.invoke([
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ])
        return (resp.content or "").strip()


# =============================================================================
# SINGLETON
# =============================================================================

_agent_instance: Optional[VoiceTicketAgent] = None

def get_agent() -> VoiceTicketAgent:
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = VoiceTicketAgent()
    return _agent_instance
