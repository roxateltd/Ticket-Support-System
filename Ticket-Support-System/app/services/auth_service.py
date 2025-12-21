from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.utils.logger import logger
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
import jwt
from app.config import settings

# Password hashing - use argon2 to avoid bcrypt issues
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


class AuthService:
    """Service layer for authentication operations"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using argon2"""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(user_id: int, username: str, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token"""
        if expires_delta is None:
            expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        expire = datetime.utcnow() + expires_delta
        to_encode = {"sub": str(user_id), "username": username, "exp": expire}
        
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def register_user(db: Session, user_data: UserCreate) -> User:
        """Register a new user"""
        try:
            # Check if user already exists
            existing_user = db.query(User).filter(User.username == user_data.username).first()
            if existing_user:
                logger.warning(f"User registration failed: username already exists - {user_data.username}")
                raise ValueError("Username already exists")
            
            # Create new user
            db_user = User(
                username=user_data.username,
                email=user_data.email,
                password_hash=AuthService.hash_password(user_data.password),
                role=user_data.role,
                company_id=user_data.company_id,
                department_id=user_data.department_id
            )
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"User registered: username={db_user.username}, role={db_user.role}, company_id={db_user.company_id}, department_id={db_user.department_id}")
            return db_user
        except Exception as e:
            db.rollback()
            logger.error(f"Error registering user: {str(e)}")
            raise
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> User:
        """Authenticate a user by username and password"""
        try:
            user = db.query(User).filter(User.username == username).first()
            
            if not user or not AuthService.verify_password(password, user.password_hash):
                logger.warning(f"Authentication failed for username: {username}")
                raise ValueError("Invalid credentials")
            
            logger.info(f"User authenticated: {username}")
            return user
        except Exception as e:
            logger.error(f"Error authenticating user: {str(e)}")
            raise
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        """Get user by ID"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                logger.warning(f"User not found: ID={user_id}")
                raise ValueError("User not found")
            return user
        except Exception as e:
            logger.error(f"Error fetching user {user_id}: {str(e)}")
            raise    
    @staticmethod
    def verify_token(token: str) -> int:
        """Verify JWT token and return user ID"""
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            user_id: int = int(payload.get("sub"))
            if user_id is None:
                logger.warning("Token verification failed: no user ID in token")
                raise ValueError("Invalid token")
            return user_id
        except jwt.ExpiredSignatureError:
            logger.warning("Token verification failed: token expired")
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError:
            logger.warning("Token verification failed: invalid token")
            raise ValueError("Invalid token")
        except Exception as e:
            logger.error(f"Error verifying token: {str(e)}")
            raise ValueError("Invalid token")