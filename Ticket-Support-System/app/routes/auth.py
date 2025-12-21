from fastapi import APIRouter, Depends, status, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse, APIKeyResponse, APIKeyStatus
from app.services.auth_service import AuthService
from app.services.api_key_service import APIKeyService
from app.utils.logger import logger

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    try:
        user = AuthService.register_user(db, user_data)
        return user
    except ValueError as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Error registering user: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token"""
    try:
        user = AuthService.authenticate_user(db, user_data.username, user_data.password)
        access_token = AuthService.create_access_token(user.id, user.username)
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    except ValueError as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    except Exception as e:
        logger.error(f"Error during login: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.post("/api-key/generate", response_model=APIKeyResponse)
async def generate_api_key(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """Generate a new API key for the authenticated user"""
    try:
        # Extract user from JWT token
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid authorization header")
        
        token = authorization.split(" ")[1]
        user_id = AuthService.verify_token(token)
        
        # Generate API key
        api_key = APIKeyService.create_api_key_for_user(db, user_id)
        
        return APIKeyResponse(
            api_key=api_key,
            message="Keep this API key safe and never share it"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating API key: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to generate API key")


@router.get("/api-key/status", response_model=APIKeyStatus)
async def get_api_key_status(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """Check if user has an active API key"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid authorization header")
        
        token = authorization.split(" ")[1]
        user_id = AuthService.verify_token(token)
        
        from app.models.user import User
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
        return APIKeyStatus(
            has_api_key=user.api_key is not None,
            created_at=user.created_at if user.api_key else None
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking API key status: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to check API key status")


@router.post("/api-key/revoke")
async def revoke_api_key(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """Revoke the user's API key"""
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid authorization header")
        
        token = authorization.split(" ")[1]
        user_id = AuthService.verify_token(token)
        
        APIKeyService.revoke_api_key(db, user_id)
        
        return {"message": "API key revoked successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error revoking API key: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to revoke API key")


@router.post("/login-with-api-key", response_model=Token)
async def login_with_api_key(
    x_api_key: str = Header(None),
    db: Session = Depends(get_db)
):
    """Login using API key and receive JWT token"""
    try:
        if not x_api_key:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="API key is required")
        
        # Validate API key
        user = APIKeyService.validate_api_key(db, x_api_key)
        
        # Create JWT token
        access_token = AuthService.create_access_token(user.id, user.username)
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"API key login error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    except Exception as e:
        logger.error(f"Error during API key login: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")