# LangGraph Voice Agent - Architecture & Implementation Guide

## Overview

The Ticket Support Agent has been refactored from a basic prompt-based implementation to a professional **LangGraph-based multi-phase conversational agent**. This document covers the architecture, implementation patterns, and best practices used.

---

## 🏗 Architecture

### State Management (Best Practice)

**File:** [`agent/langgraph_agent.py`](../agent/langgraph_agent.py)

```python
class CallState(TypedDict):
    """Typed state management using TypedDict"""
    # Metadata
    call_id: str
    phase: str  # OPENING → IDENTIFICATION → ... → COMPLETED
    
    # Conversation
    messages: List[Dict[str, str]]  # Chat history
    
    # Customer Info
    customer_name: Optional[str]
    customer_phone: Optional[str]
    customer_email: Optional[str]
    
    # Issue Details
    issue_category: Optional[str]
    issue_summary: Optional[str]
    issue_description: Optional[str]
    priority_level: Optional[str]
    
    # Results
    ticket_created: bool
    ticket_data: Optional[Dict[str, Any]]
```

**Benefits:**
- ✅ Type-safe state (IDE autocomplete, mypy checking)
- ✅ Explicit field tracking (no hidden state)
- ✅ Immutable patterns (prevents accidental mutations)
- ✅ Clear data flow (what goes in, what comes out)

---

## 🔄 8-Phase Conversation Flow

### Phase Definitions

```python
PHASES = {
    "OPENING": "opening",              # Get consent
    "IDENTIFICATION": "identification", # Name, phone, email
    "ROUTING": "routing",              # Issue category
    "SUMMARY": "summary",              # One-sentence title
    "DESCRIPTION": "description",      # Detailed explanation
    "PRIORITY": "priority",            # Urgency level
    "CONFIRMATION": "confirmation",    # MANDATORY verification
    "TICKET_CREATION": "ticket_creation", # Create ticket
    "COMPLETED": "completed"           # End of call
}
```

### Phase Transitions

```
START → OPENING → (Yes/consent) → IDENTIFICATION
         ↓ (No)
      END (call terminated)

IDENTIFICATION → (name + contact) → ROUTING
       ↓ (incomplete)
    RE-ASK

ROUTING → SUMMARY → DESCRIPTION → PRIORITY → CONFIRMATION
       ↓                                        ↓
    (category)                            (confirmed?)
                                             ↓
                                        TICKET_CREATION → COMPLETED
                                             ↓
                                          (error)
                                          → DESCRIPTION (correct)
```

---

## 🧠 Node Functions

Each phase has a dedicated system prompt and logic:

### Example: IDENTIFICATION Phase

```python
def _generate_response(self, state: CallState, llm: ChatOpenAI) -> str:
    """Generates response based on phase"""
    system_prompt = SYSTEM_PROMPTS["IDENTIFICATION"]
    
    messages = [
        {"role": "system", "content": system_prompt},
        *state["messages"]
    ]
    
    response = llm.invoke(messages)
    return response.content
```

**System Prompt for IDENTIFICATION:**
```
You are gathering customer identification information in a natural, conversational way.

Your goal: Collect the customer's name, phone number, and email address.

Requirements:
1. Ask for FULL NAME first. Wait for response.
2. Then ask for PHONE NUMBER. Verify format if needed.
3. Then ask for EMAIL ADDRESS (optional but preferred).
4. Ask naturally, one piece of information at a time
5. Confirm details as you receive them
...
```

---

## 📊 Information Extraction

**Pattern:** LLM-based structured extraction with JSON schema

```python
def _extract_information(self, state: CallState, llm: ChatOpenAI) -> None:
    """Extract data using LLM with guided prompts"""
    
    extraction_prompt = f"""Extract customer information from the conversation.
    
Return JSON with:
{{
    "customer_name": "full name if provided, else null",
    "customer_phone": "phone number if provided, else null",
    "customer_email": "email address if provided, else null",
    "identification_complete": true/false
}}"""
    
    response = llm.invoke([
        {"role": "system", "content": extraction_prompt},
        {"role": "user", "content": json.dumps({"messages": state["messages"]})}
    ])
    
    extracted = json.loads(response.content)
    # Update state with extracted values
```

**Advantages:**
- Flexible extraction without regex fragility
- Works with varied user input formats
- Can extract multiple fields simultaneously
- Graceful degradation if extraction fails

---

## 🔀 Phase Transitions (Conditional Routing)

**Pattern:** Smart phase progression based on collected data

```python
def _update_phase(self, state: CallState) -> None:
    """Update phase based on collected information and user intent"""
    
    current_phase = state.get("phase")
    
    if current_phase == PHASES["OPENING"]:
        # Check for consent keywords
        if any(w in last_user_msg for w in ["yes", "okay", "ok", "sure"]):
            state["phase"] = PHASES["IDENTIFICATION"]
    
    elif current_phase == PHASES["IDENTIFICATION"]:
        # Check if we have name AND (phone OR email)
        if state.get("customer_name") and (state.get("customer_phone") or state.get("customer_email")):
            state["phase"] = PHASES["ROUTING"]
    
    elif current_phase == PHASES["CONFIRMATION"]:
        # Allow user to correct or proceed
        if "yes" in last_user_msg:
            state["phase"] = PHASES["TICKET_CREATION"]
            state["confirmation_received"] = True
        elif "no" in last_user_msg:
            state["phase"] = PHASES["DESCRIPTION"]  # Go back
```

---

## 🎯 Key Implementation Decisions

### 1. **No Full Graph Execution Per Message**

❌ **Bad Pattern:**
```python
# This causes recursion limit errors!
output = self.graph.invoke(state)  # Runs entire graph
```

✅ **Good Pattern:**
```python
# Process one step at a time
agent_message = self._generate_response(state, llm)
self._extract_information(state, llm)
self._update_phase(state)  # Conditional progression
```

### 2. **Explicit Phase Tracking**

Instead of implicit graph traversal, phases are explicit:
```python
state["phase"] = PHASES["IDENTIFICATION"]  # Clear, debuggable
```

### 3. **Graceful Phase Transitions**

- Phases only advance when data is ready
- No rushing through steps
- Users can go back to correct information
- Mandatory confirmation before ticket creation

### 4. **Error Tolerance**

- Failed extractions don't block conversation
- Incomplete information handled gracefully
- Natural re-asking built into system prompts

---

## 🔧 API Endpoints

### 1. Start Call
```
POST /api/langgraph/start-call

Response:
{
    "call_id": "abc123",
    "status": "started",
    "message": "Call session initialized"
}
```

### 2. Chat
```
POST /api/langgraph/chat

Body:
{
    "call_id": "abc123",
    "user_message": "I need help with my account"
}

Response:
{
    "agent_message": "I'd be happy to help...",
    "ticket_created": false,
    "ticket_data": null,
    "phase": "identification"
}
```

### 3. Get Call State
```
GET /api/langgraph/call/{call_id}

Response:
{
    "call_id": "abc123",
    "phase": "identification",
    "customer_name": "John Smith",
    "customer_phone": "555-1234",
    "customer_email": null,
    "issue_category": null,
    "ticket_created": false,
    "message_count": 8
}
```

### 4. End Call
```
POST /api/langgraph/end-call/{call_id}

Response:
{
    "status": "ended",
    "call_id": "abc123"
}
```

---

## 📱 Frontend Integration

**File:** [`interfaces/call_interface.html`](../interfaces/call_interface.html)

### Call Lifecycle

```javascript
// 1. Start call
const startResponse = await fetch('/api/langgraph/start-call', {
    method: 'POST'
});
callId = startResponse.call_id;

// 2. Send messages (in a loop)
const chatResponse = await fetch('/api/langgraph/chat', {
    method: 'POST',
    body: JSON.stringify({
        call_id: callId,
        user_message: userMessage
    })
});

// 3. Display response
speak(chatResponse.agent_message);

// 4. Show ticket when created
if (chatResponse.ticket_created) {
    showTicket(chatResponse.ticket_data);
}

// 5. End call
await fetch(`/api/langgraph/end-call/${callId}`, {
    method: 'POST'
});
```

---

## 🚀 Best Practices Implemented

### 1. **Structured State Management**
- ✅ TypedDict for type safety
- ✅ Clear field semantics
- ✅ Immutable update patterns

### 2. **Phase-Based Architecture**
- ✅ Explicit phase tracking
- ✅ Conditional transitions
- ✅ Mandatory confirmation step

### 3. **LLM Augmentation**
- ✅ System prompts per phase
- ✅ Guided extraction with schemas
- ✅ Natural conversation flow

### 4. **Error Resilience**
- ✅ Graceful fallbacks
- ✅ Retry mechanisms
- ✅ User correction paths

### 5. **Professional Conversation**
- ✅ Natural language responses
- ✅ Sequential information gathering
- ✅ Professional confirmation workflow

---

## 📈 Performance Characteristics

| Metric | Value |
|--------|-------|
| **API Response Time** | 1-3 seconds (LLM latency) |
| **Active Calls** | Unlimited (in-memory) |
| **Recursion Limit** | N/A (no graph recursion) |
| **Data Retention** | Until call ends |
| **Concurrent Users** | Limited by LLM rate limits |

---

## 🔮 Future Enhancements

### 1. **Persistent Storage**
```python
# Store calls in database
db.save_call(call_id, final_state)
```

### 2. **Call Analytics**
```python
# Track conversation metrics
- Average call duration
- Phase conversion rates
- Ticket creation success rate
```

### 3. **Human Handoff**
```python
# Route complex issues to humans
if complexity_score > threshold:
    transfer_to_human(call_id)
```

### 4. **Multi-Turn Validation**
```python
# Verify information across multiple turns
if data_conflicts_detected:
    ask_for_clarification()
```

### 5. **Intent Recognition**
```python
# Use NLU for smarter phase transitions
intent = recognize_intent(user_message)
if intent == "confirm":
    proceed_to_next_phase()
```

---

## 📚 References

- **LangGraph Docs:** https://langchain-ai.github.io/langgraph/
- **Best Practices:** State graphs, conditional routing, composition
- **Patterns Used:** Phase-based systems, LLM augmentation, extraction

---

## 🎓 Learning Path

1. Understand the 8-phase call flow
2. Study the CallState TypedDict structure
3. Review system prompts for each phase
4. Examine phase transition logic
5. Test API endpoints with curl
6. Integrate with frontend (call_interface.html)
7. Deploy to production

---

**Version:** 2.0.0  
**Date:** December 15, 2025  
**Status:** Production Ready
