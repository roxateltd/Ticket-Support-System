"""
Backend Implementation Guide: Call Logging API

Instructions to implement the POST /calls/ endpoint and calls table in the HR Ticket backend
"""

# ============================================================================
# STEP 1: Create Database Table
# ============================================================================
# Execute the SQL from CALLS_TABLE_SCHEMA.sql in your PostgreSQL database:
#
# psql -h 31.97.217.73 -U husain -d hrtickets -f CALLS_TABLE_SCHEMA.sql
#
# Or execute directly in psql:
# \c hrtickets
# \i CALLS_TABLE_SCHEMA.sql

# The table will have these columns:
# - id: UUID primary key
# - call_id: Unique call identifier from agent
# - caller_name: Employee name
# - caller_job_number: Employee job number
# - duration_seconds: Call duration
# - status: completed, failed, cancelled, no_show
# - recording_url: AWS S3 URL to recording
# - transcript: Full conversation text
# - ticket_id: Associated ticket (optional)
# - created_at: When call started
# - ended_at: When call ended
# - metadata: Additional JSON data


# ============================================================================
# STEP 2: Add API Endpoint to Backend
# ============================================================================
# Location: Your backend routes file (e.g., routes/calls.py or routes/tickets.py)
#
# The implementation should:
# 1. Accept POST request with call data
# 2. Validate call_id is unique
# 3. Insert into calls table
# 4. Return created call record
# 5. Handle errors gracefully

# See CALLS_API_SPEC.py for full implementation examples


# ============================================================================
# STEP 3: Update Backend Requirements
# ============================================================================
# Ensure your backend has:
# - FastAPI or Flask installed
# - Database driver (asyncpg for async, psycopg2 for sync)
# - Pydantic for data validation


# ============================================================================
# STEP 4: Register the Route
# ============================================================================
# Add to your main backend app:
#
# from routes.calls import router as calls_router
# app.include_router(calls_router)


# ============================================================================
# STEP 5: Test the Endpoint
# ============================================================================
# Once implemented, test with:

# curl -X POST http://localhost:8080/calls/ \
#   -H "Content-Type: application/json" \
#   -H "X-API-Key: sk_S6pEL3lzPYpB6QUyv6fnXAuER7sjD5zvzsnhUflWW1E" \
#   -d '{
#     "call_id": "test_call_123",
#     "caller_name": "Test User",
#     "caller_job_number": "111",
#     "duration_seconds": 120,
#     "status": "completed",
#     "recording_url": "s3://bucket/recording.wav",
#     "transcript": "This is a test transcript",
#     "created_at": "2024-12-28T12:00:00",
#     "ended_at": "2024-12-28T12:02:00"
#   }'


# ============================================================================
# STEP 6: Verify Agent Auto-Saves Calls
# ============================================================================
# Once endpoint is ready:
# 1. The agent will automatically save all calls to this endpoint
# 2. Each call will include: caller info, duration, transcript, ticket ID
# 3. Failed calls will also be logged
# 4. No code changes needed in the agent!


# ============================================================================
# Python FastAPI Implementation (Minimal Example)
# ============================================================================

# In routes/calls.py:

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/calls", tags=["calls"])

class CallCreate(BaseModel):
    call_id: str
    caller_name: str
    caller_job_number: str
    duration_seconds: int
    status: str
    recording_url: Optional[str] = None
    transcript: str
    ticket_id: Optional[str] = None
    created_at: datetime
    ended_at: Optional[datetime] = None
    metadata: Optional[dict] = None

class CallResponse(BaseModel):
    id: str
    call_id: str
    caller_name: str
    caller_job_number: str
    duration_seconds: int
    status: str
    created_at: datetime

@router.post("/", response_model=CallResponse, status_code=201)
async def create_call(call: CallCreate, db = Depends(get_db)):
    """Create a new call record"""
    try:
        # Check if call already exists
        existing = await db.fetch_one(
            "SELECT id FROM calls WHERE call_id = %s",
            (call.call_id,)
        )
        if existing:
            raise HTTPException(status_code=400, detail=f"Call {call.call_id} already exists")
        
        # Insert call record
        call_uuid = str(uuid.uuid4())
        
        query = """
        INSERT INTO calls (
            id, call_id, caller_name, caller_job_number, duration_seconds,
            status, recording_url, transcript, ticket_id, created_at, ended_at, metadata
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id, call_id, caller_name, caller_job_number, duration_seconds, status, created_at
        """
        
        result = await db.fetch_one(
            query,
            (
                call_uuid,
                call.call_id,
                call.caller_name,
                call.caller_job_number,
                call.duration_seconds,
                call.status,
                call.recording_url,
                call.transcript,
                call.ticket_id,
                call.created_at,
                call.ended_at,
                call.metadata
            )
        )
        
        logger.info(f"Call recorded: {call.call_id} from {call.caller_name} ({call.caller_job_number})")
        
        return CallResponse(**result)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating call: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{call_id}", response_model=CallResponse)
async def get_call(call_id: str, db = Depends(get_db)):
    """Get a specific call by ID"""
    result = await db.fetch_one(
        "SELECT id, call_id, caller_name, caller_job_number, duration_seconds, status, created_at FROM calls WHERE call_id = %s",
        (call_id,)
    )
    
    if not result:
        raise HTTPException(status_code=404, detail=f"Call {call_id} not found")
    
    return CallResponse(**result)

@router.get("/job/{job_number}")
async def get_calls_by_job(job_number: str, limit: int = Query(50), offset: int = Query(0), db = Depends(get_db)):
    """Get all calls for an employee"""
    calls = await db.fetch(
        "SELECT id, call_id, caller_name, caller_job_number, duration_seconds, status, created_at FROM calls WHERE caller_job_number = %s ORDER BY created_at DESC LIMIT %s OFFSET %s",
        (job_number, limit, offset)
    )
    
    total = await db.fetch_one(
        "SELECT COUNT(*) as count FROM calls WHERE caller_job_number = %s",
        (job_number,)
    )
    
    return {
        "job_number": job_number,
        "total": total['count'],
        "calls": [CallResponse(**call) for call in calls]
    }


# ============================================================================
# SQL Commands for PostgreSQL
# ============================================================================
# Execute these commands directly:

# Connect to database:
# psql -h 31.97.217.73 -U husain -d hrtickets

# Create table:
# CREATE TABLE IF NOT EXISTS calls (
#     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
#     call_id VARCHAR(255) NOT NULL UNIQUE,
#     caller_name VARCHAR(255) NOT NULL,
#     caller_job_number VARCHAR(50) NOT NULL,
#     duration_seconds INTEGER NOT NULL DEFAULT 0,
#     status VARCHAR(50) NOT NULL DEFAULT 'completed',
#     recording_url TEXT,
#     transcript TEXT NOT NULL,
#     ticket_id UUID,
#     created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
#     ended_at TIMESTAMP,
#     metadata JSONB,
#     created_by VARCHAR(255) DEFAULT 'agent'
# );

# Create indexes:
# CREATE INDEX idx_calls_caller_job_number ON calls(caller_job_number);
# CREATE INDEX idx_calls_created_at ON calls(created_at DESC);
# CREATE INDEX idx_calls_ticket_id ON calls(ticket_id);


# ============================================================================
# Summary
# ============================================================================
# After implementation:
# 1. All calls will auto-save to the database
# 2. Caller name, job number, duration saved
# 3. Full transcript stored
# 4. Recording URLs from S3 included
# 5. Ticket IDs linked when available
# 6. Can query calls by job number, date range, status
