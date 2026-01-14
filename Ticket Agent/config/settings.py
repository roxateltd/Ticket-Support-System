"""
Configuration Management for Ticket Agent

This module handles all application settings, environment variables,
and configuration management using Pydantic Settings.
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict


class APIConfig(BaseSettings):
    """API Configuration"""
    
    base_url: str = Field(
        default="http://localhost:8080",
        description="Ticket Support System API base URL"
    )
    api_key: str = Field(
        default="",
        description="API Key for ticket creation"
    )
    timeout: int = Field(
        default=30,
        description="API request timeout in seconds"
    )
    max_retries: int = Field(
        default=3,
        description="Maximum number of API retry attempts"
    )
    retry_delay: float = Field(
        default=1.0,
        description="Delay between retry attempts in seconds"
    )
    
    class Config:
        env_prefix = ""  # No prefix - use BASE_URL and API_KEY directly


class LLMConfig(BaseSettings):
    """LLM/AI Configuration"""
    
    provider: str = Field(
        default="openai",
        description="LLM provider: 'openai' or 'anthropic'"
    )
    api_key: str = Field(
        default="",
        description="LLM API key"
    )
    model: str = Field(
        default="gpt-4",
        description="Model name to use"
    )
    temperature: float = Field(
        default=0.7,
        description="Temperature for response generation (0-1)"
    )
    max_tokens: int = Field(
        default=1000,
        description="Maximum tokens per response"
    )
    enable_cache: bool = Field(
        default=True,
        description="Enable response caching"
    )
    cache_ttl_seconds: int = Field(
        default=3600,
        description="Cache time-to-live in seconds"
    )
    max_retries: int = Field(
        default=3,
        description="Maximum retry attempts for LLM calls"
    )
    retry_delay_ms: int = Field(
        default=1000,
        description="Initial retry delay in milliseconds"
    )
    
    class Config:
        env_prefix = "LLM_"


class SpeechConfig(BaseSettings):
    """Speech Processing Configuration"""
    
    stt_provider: str = Field(
        default="openai",
        description="Speech-to-text provider: 'openai', 'google', 'azure'"
    )
    tts_provider: str = Field(
        default="google",
        description="Text-to-speech provider: 'google', 'azure', 'pyttsx3'"
    )
    stt_language: str = Field(
        default="en",
        description="Language code for speech recognition"
    )
    tts_language: str = Field(
        default="en",
        description="Language code for text-to-speech"
    )
    audio_format: str = Field(
        default="wav",
        description="Audio format: 'wav', 'mp3', 'm4a'"
    )
    sample_rate: int = Field(
        default=16000,
        description="Audio sample rate in Hz"
    )
    
    class Config:
        env_prefix = "SPEECH_"


class ConversationConfig(BaseSettings):
    """Conversation Settings"""
    
    max_retries_on_error: int = Field(
        default=3,
        description="Max retries for invalid input"
    )
    conversation_timeout: int = Field(
        default=300,
        description="Conversation timeout in seconds"
    )
    greeting_message: str = Field(
        default="Hello! Thank you for contacting support. How can I help you today?",
        description="Initial greeting message"
    )
    confirmation_required: bool = Field(
        default=True,
        description="Require customer confirmation before creating ticket"
    )
    collect_email: bool = Field(
        default=True,
        description="Collect email address from customer"
    )
    collect_phone: bool = Field(
        default=True,
        description="Collect phone number from customer"
    )
    
    class Config:
        env_prefix = "CONVERSATION_"


class AWSConfig(BaseSettings):
    """AWS Configuration for S3 storage"""
    
    access_key: str = Field(
        default="",
        description="AWS Access Key ID"
    )
    secret_key: str = Field(
        default="",
        description="AWS Secret Access Key"
    )
    region: str = Field(
        default="us-east-1",
        description="AWS Region"
    )
    s3_bucket_name: str = Field(
        default="ticket-agent-storage",
        description="S3 bucket name for storing recordings and transcripts"
    )
    
    class Config:
        env_prefix = "AWS_"


class TicketConfig(BaseSettings):
    """Ticket Creation Configuration"""
    
    default_priority: str = Field(
        default="medium",
        description="Default priority level"
    )
    priority_levels: List[str] = Field(
        default=["low", "medium", "high", "critical"],
        description="Valid priority levels"
    )
    supported_departments: List[str] = Field(
        default=["general", "billing", "technical", "account", "other"],
        description="List of supported departments"
    )
    auto_assign: bool = Field(
        default=False,
        description="Auto-assign tickets to agents"
    )
    require_description: bool = Field(
        default=True,
        description="Require detailed description"
    )
    min_description_length: int = Field(
        default=10,
        description="Minimum description length in characters"
    )
    
    class Config:
        env_prefix = "TICKET_"


class LoggingConfig(BaseSettings):
    """Logging Configuration"""
    
    level: str = Field(
        default="INFO",
        description="Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL"
    )
    file_path: str = Field(
        default="logs/ticket_agent.log",
        description="Log file path"
    )
    max_bytes: int = Field(
        default=10485760,  # 10MB
        description="Max log file size in bytes"
    )
    backup_count: int = Field(
        default=5,
        description="Number of backup log files to keep"
    )
    format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log message format"
    )
    console_output: bool = Field(
        default=True,
        description="Log to console in addition to file"
    )
    
    class Config:
        env_prefix = "LOG_"


class SecurityConfig(BaseSettings):
    """Security Configuration"""
    
    mask_pii: bool = Field(
        default=True,
        description="Mask PII in logs"
    )
    rate_limit_enabled: bool = Field(
        default=True,
        description="Enable API rate limiting"
    )
    rate_limit_requests: int = Field(
        default=100,
        description="Requests per window"
    )
    rate_limit_window: int = Field(
        default=60,
        description="Rate limit window in seconds"
    )
    validate_ssl: bool = Field(
        default=True,
        description="Validate SSL certificates"
    )
    allowed_origins: List[str] = Field(
        default=["*"],
        description="CORS allowed origins"
    )
    
    class Config:
        env_prefix = "SECURITY_"


class Settings(BaseSettings):
    """Main Settings Class - Aggregates all configuration"""
    
    # App Settings
    app_name: str = Field(
        default="Ticket Agent",
        description="Application name"
    )
    environment: str = Field(
        default="development",
        description="Environment: development, staging, production"
    )
    debug: bool = Field(
        default=False,
        description="Debug mode enabled"
    )
    version: str = Field(
        default="1.0.0",
        description="Application version"
    )
    
    # Sub-configurations
    api: APIConfig = Field(default_factory=APIConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    speech: SpeechConfig = Field(default_factory=SpeechConfig)
    conversation: ConversationConfig = Field(default_factory=ConversationConfig)
    ticket: TicketConfig = Field(default_factory=TicketConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    aws: AWSConfig = Field(default_factory=AWSConfig)
    
    class Config:
        # Load from .env file
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        nested_delimiter = "__"
        extra = "allow"
    
    # Convenience properties for LLM access
    @property
    def openai_api_key(self) -> str:
        """Get OpenAI API key from LLM config"""
        return self.llm.api_key or os.getenv("OPENAI_API_KEY", "")
    
    @property
    def llm_model(self) -> str:
        """Get LLM model name"""
        return self.llm.model
    
    @property
    def llm_temperature(self) -> float:
        """Get LLM temperature"""
        return self.llm.temperature
    
    @field_validator("environment", mode="before")
    def validate_environment(cls, v):
        """Validate environment value"""
        valid_envs = ["development", "staging", "production"]
        if v not in valid_envs:
            raise ValueError(f"environment must be one of {valid_envs}")
        return v.lower()
    
    @field_validator("debug")
    def validate_debug(cls, v):
        """Validate debug value"""
        return v
    
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == "production"
    
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == "development"


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Get or create settings instance (lazy loading)
    
    Returns:
        Settings: Application settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """
    Reload settings from environment (useful for testing)
    
    Returns:
        Settings: Fresh settings instance
    """
    global _settings
    _settings = Settings()
    return _settings


# Example usage
if __name__ == "__main__":
    settings = get_settings()
    print(f"App: {settings.app_name}")
    print(f"Environment: {settings.environment}")
    print(f"Debug: {settings.debug}")
    print(f"API Base URL: {settings.api.base_url}")
    print(f"LLM Provider: {settings.llm.provider}")
    print(f"Log Level: {settings.logging.level}")
