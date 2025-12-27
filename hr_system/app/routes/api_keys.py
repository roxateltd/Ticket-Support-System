from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import APIKey, HRUser
from app.utils.permissions import get_current_user, require_admin
from datetime import datetime, timedelta
from pydantic import BaseModel
from typing import List, Optional
import uuid

router = APIRouter()

class APIKeyCreate(BaseModel):
    name: str
    description: Optional[str] = None
    expires_in_days: Optional[int] = None  # None = never expires

class APIKeyResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    key: str  # Only shown on creation
    is_active: bool
    created_at: str
    expires_at: Optional[str]

    class Config:
        from_attributes = True

class APIKeyListResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    is_active: bool
    created_at: str
    last_used_at: Optional[str]
    expires_at: Optional[str]

    class Config:
        from_attributes = True

@router.post("/", response_model=APIKeyResponse)
async def create_api_key(
    api_key_data: APIKeyCreate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_admin)
):
    """Create a new API key for the agent (Admin only)"""
    
    # Generate secure API key
    key = APIKey.generate_key()
    
    # Calculate expiration date if specified
    expires_at = None
    if api_key_data.expires_in_days:
        expires_at = datetime.utcnow() + timedelta(days=api_key_data.expires_in_days)
    
    # Create API key record
    db_api_key = APIKey(
        user_id=current_user.id,
        key=key,
        name=api_key_data.name,
        description=api_key_data.description,
        expires_at=expires_at
    )
    
    db.add(db_api_key)
    db.commit()
    db.refresh(db_api_key)
    
    return {
        "id": str(db_api_key.id),
        "name": db_api_key.name,
        "description": db_api_key.description,
        "key": key,  # Return the full key only on creation
        "is_active": db_api_key.is_active,
        "created_at": db_api_key.created_at.isoformat(),
        "expires_at": db_api_key.expires_at.isoformat() if db_api_key.expires_at else None
    }

@router.get("/", response_model=List[APIKeyListResponse])
async def list_api_keys(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_admin)
):
    """List all API keys for the current user (Admin only)"""
    api_keys = db.query(APIKey).filter(APIKey.user_id == current_user.id).all()
    return api_keys

@router.get("/{key_id}", response_model=APIKeyListResponse)
async def get_api_key(
    key_id: str,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_admin)
):
    """Get API key details (Admin only)"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    return api_key

@router.delete("/{key_id}")
async def delete_api_key(
    key_id: str,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_admin)
):
    """Delete/revoke an API key (Admin only)"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    db.delete(api_key)
    db.commit()
    
    return {"message": "API key revoked successfully"}

@router.post("/{key_id}/toggle")
async def toggle_api_key(
    key_id: str,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_admin)
):
    """Enable/disable an API key (Admin only)"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    api_key.is_active = not api_key.is_active
    db.commit()
    db.refresh(api_key)
    
    return {
        "message": f"API key {'enabled' if api_key.is_active else 'disabled'} successfully",
        "is_active": api_key.is_active
    }
