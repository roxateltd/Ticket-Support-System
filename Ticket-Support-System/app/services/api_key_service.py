"""Service for managing API keys"""

import secrets
import hashlib
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.logger import logger


class APIKeyService:
    """Service for generating and validating API keys"""
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate a new secure API key"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def hash_api_key(api_key: str) -> str:
        """Hash API key for secure storage"""
        return hashlib.sha256(api_key.encode()).hexdigest()
    
    @staticmethod
    def create_api_key_for_user(db: Session, user_id: int) -> str:
        """Generate and save API key for user"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise ValueError("User not found")
            
            # Generate new API key
            api_key = APIKeyService.generate_api_key()
            
            # Update user with new API key
            user.api_key = api_key
            db.commit()
            db.refresh(user)
            
            logger.info(f"API key generated for user: {user.username}")
            return api_key
        except Exception as e:
            logger.error(f"Error creating API key: {str(e)}")
            db.rollback()
            raise
    
    @staticmethod
    def validate_api_key(db: Session, api_key: str) -> User:
        """Validate API key and return associated user"""
        try:
            if not api_key:
                raise ValueError("API key is required")
            
            # Find user with matching API key
            user = db.query(User).filter(User.api_key == api_key).first()
            
            if not user:
                logger.warning(f"Invalid API key attempted: {api_key[:10]}...")
                raise ValueError("Invalid API key")
            
            logger.info(f"API key validated for user: {user.username}")
            return user
        except Exception as e:
            logger.error(f"Error validating API key: {str(e)}")
            raise
    
    @staticmethod
    def revoke_api_key(db: Session, user_id: int) -> bool:
        """Revoke API key for user"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise ValueError("User not found")
            
            user.api_key = None
            db.commit()
            
            logger.info(f"API key revoked for user: {user.username}")
            return True
        except Exception as e:
            logger.error(f"Error revoking API key: {str(e)}")
            db.rollback()
            raise
