from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Call, HRUser
from app.utils.permissions import require_hr_or_admin
from pydantic import BaseModel
import uuid

router = APIRouter()

class CallCreate(BaseModel):
    caller_name: str
    caller_job_number: str
    duration_seconds: int = 0
    transcript: Optional[str] = None
    recording_url: Optional[str] = None
    ticket_id: Optional[uuid.UUID] = None
    status: str = "completed"

class CallResponse(BaseModel):
    id: uuid.UUID
    caller_name: str
    caller_job_number: str
    call_timestamp: datetime
    duration_seconds: int
    transcript: Optional[str] = None
    recording_url: Optional[str] = None
    ticket_id: Optional[uuid.UUID] = None
    status: str
    agent_id: Optional[uuid.UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True

@router.post("/", response_model=CallResponse)
async def create_call(
    call: CallCreate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Create a new call log"""
    db_call = Call(
        caller_name=call.caller_name,
        caller_job_number=call.caller_job_number,
        agent_id=current_user.id,
        duration_seconds=call.duration_seconds,
        transcript=call.transcript,
        recording_url=call.recording_url,
        ticket_id=call.ticket_id,
        status=call.status
    )
    db.add(db_call)
    db.commit()
    db.refresh(db_call)
    return db_call

@router.get("/", response_model=List[CallResponse])
async def get_calls(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    caller_name: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get all calls with filtering"""
    query = db.query(Call).order_by(desc(Call.call_timestamp))
    
    # Filter by caller name
    if caller_name:
        query = query.filter(Call.caller_name.ilike(f"%{caller_name}%"))
    
    # Filter by date range
    if start_date:
        query = query.filter(Call.call_timestamp >= start_date)
    if end_date:
        # Add one day to include all calls on end_date
        query = query.filter(Call.call_timestamp < end_date + timedelta(days=1))
    
    calls = query.offset(skip).limit(limit).all()
    return calls

@router.get("/{call_id}", response_model=CallResponse)
async def get_call(
    call_id: str,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get a specific call"""
    call = db.query(Call).filter(Call.id == call_id).first()
    if not call:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Call not found"
        )
    return call

@router.put("/{call_id}", response_model=CallResponse)
async def update_call(
    call_id: str,
    call_update: CallCreate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Update a call"""
    db_call = db.query(Call).filter(Call.id == call_id).first()
    if not db_call:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Call not found"
        )
    
    for field, value in call_update.dict(exclude_unset=True).items():
        setattr(db_call, field, value)
    
    db.commit()
    db.refresh(db_call)
    return db_call

@router.delete("/{call_id}")
async def delete_call(
    call_id: str,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Delete a call"""
    db_call = db.query(Call).filter(Call.id == call_id).first()
    if not db_call:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Call not found"
        )
    
    db.delete(db_call)
    db.commit()
    return {"message": "Call deleted"}
