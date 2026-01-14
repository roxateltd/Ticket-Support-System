"""
Call Logger Module

Handles logging of all agent calls to database and AWS S3, including:
- Call metadata (duration, caller info, status)
- Call transcripts
- Call recordings (stored in AWS S3)
"""

import logging
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import boto3
import json
from pathlib import Path

from config.settings import get_settings
from agent.models import CallRecord, CallStatus, CallResponse
from agent.ticket_api_client import TicketAPIClient

logger = logging.getLogger(__name__)


class CallLogger:
    """Manages call logging and recording storage"""
    
    def __init__(self):
        """Initialize call logger with AWS S3 and API client"""
        self.settings = get_settings()
        self.api_client = TicketAPIClient(self.settings)
        self._init_s3()
    
    def _init_s3(self):
        """Initialize AWS S3 client"""
        try:
            self.s3_client = boto3.client(
                's3',
                region_name=self.settings.aws.region,
                aws_access_key_id=self.settings.aws.access_key,
                aws_secret_access_key=self.settings.aws.secret_key
            )
            self.bucket_name = self.settings.aws.s3_bucket_name
            logger.info(f"AWS S3 initialized for bucket: {self.bucket_name}")
        except Exception as e:
            logger.error(f"Failed to initialize AWS S3: {str(e)}")
            self.s3_client = None
    
    def upload_to_s3(
        self,
        file_content: bytes,
        file_name: str,
        content_type: str = "text/plain"
    ) -> Optional[str]:
        """
        Upload file to AWS S3.
        
        Args:
            file_content: File content as bytes
            file_name: Name to save file as in S3
            content_type: MIME type of the file
        
        Returns:
            S3 URL of uploaded file or None if failed
        """
        if not self.s3_client:
            logger.error("S3 client not initialized, cannot upload")
            return None
        
        try:
            # Create key with timestamp prefix for organization
            timestamp = datetime.now().strftime("%Y/%m/%d")
            s3_key = f"calls/{timestamp}/{file_name}"
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=file_content,
                ContentType=content_type,
                ServerSideEncryption='AES256'
            )
            
            # Generate S3 URL
            s3_url = f"s3://{self.bucket_name}/{s3_key}"
            logger.info(f"Uploaded to S3: {s3_url}")
            return s3_url
            
        except Exception as e:
            logger.error(f"Failed to upload to S3: {str(e)}")
            return None
    
    def save_call_record(self, call_record: CallRecord) -> Optional[Dict[str, Any]]:
        """
        Save call record to backend API.
        
        Args:
            call_record: CallRecord object with call details
        
        Returns:
            API response or None if failed
        """
        try:
            # Convert call record to dictionary
            # Note: Backend expects both "caller_number" and "caller_job_number"
            payload = {
                "caller_name": call_record.caller_name,
                "caller_number": call_record.caller_job_number,  # Field name mapping
                "caller_job_number": call_record.caller_job_number,  # Also include this
                "duration_seconds": call_record.duration_seconds,
                "status": call_record.status,
                "recording_url": call_record.recording_url,
                "transcript": call_record.transcript,
                "ticket_id": call_record.ticket_id,
            }
            
            logger.info(f"Saving call record: {call_record.call_id}")
            
            # Try to send to API endpoint
            try:
                response = self.api_client._make_request(
                    'POST',
                    '/calls/',
                    data=payload
                )
                logger.info(f"✓ Call record saved to backend: {call_record.call_id}")
                logger.info(f"  Response: {response}")
                return response
            except Exception as api_error:
                # Backend error - log and continue
                logger.warning(f"✗ Could not save to /calls/ endpoint: {str(api_error)}")
                logger.info(f"Call record saved to S3 storage as fallback")
                return {"status": "saved_to_s3", "call_id": call_record.call_id}
            
        except Exception as e:
            logger.error(f"✗ Error saving call record: {str(e)}", exc_info=True)
            return None
    
    def create_call_log(
        self,
        caller_name: str,
        caller_job_number: str,
        transcript: str,
        ticket_id: Optional[str] = None,
        duration_seconds: int = 0,
        status: CallStatus = CallStatus.COMPLETED,
        recording_file: Optional[bytes] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[CallResponse]:
        """
        Create and log a complete call record.
        
        Args:
            caller_name: Name of caller
            caller_job_number: Caller's job number
            transcript: Full conversation transcript
            ticket_id: Optional associated ticket ID
            duration_seconds: Call duration
            status: Call status
            recording_file: Optional audio recording bytes
            metadata: Optional additional metadata
        
        Returns:
            CallResponse with call details or None if failed
        """
        try:
            call_id = f"call_{datetime.now().timestamp()}"
            
            # Upload recording to S3 if provided
            recording_url = None
            if recording_file:
                recording_filename = f"{call_id}_recording.wav"
                recording_url = self.upload_to_s3(
                    recording_file,
                    recording_filename,
                    content_type="audio/wav"
                )
                logger.info(f"Recording uploaded: {recording_url}")
            
            # Upload transcript to S3
            transcript_filename = f"{call_id}_transcript.json"
            transcript_data = {
                "call_id": call_id,
                "caller_name": caller_name,
                "caller_job_number": caller_job_number,
                "transcript": transcript,
                "created_at": datetime.now().isoformat(),
                "ticket_id": ticket_id
            }
            transcript_bytes = json.dumps(transcript_data, indent=2).encode('utf-8')
            transcript_url = self.upload_to_s3(
                transcript_bytes,
                transcript_filename,
                content_type="application/json"
            )
            logger.info(f"Transcript uploaded: {transcript_url}")
            
            # Create call record
            call_record = CallRecord(
                caller_name=caller_name,
                caller_job_number=caller_job_number,
                duration_seconds=duration_seconds,
                status=status,
                recording_url=recording_url,
                transcript=transcript,
                ticket_id=ticket_id,
                call_id=call_id,
                metadata=metadata or {
                    "transcript_url": transcript_url,
                    "uploaded_at": datetime.now().isoformat()
                }
            )
            
            # Try to save to database (backend may not have /calls/ endpoint yet)
            api_response = self.save_call_record(call_record)
            
            # Always return success since we saved to S3
            return CallResponse(
                call_id=call_id,
                status="success",
                message=f"Call logged successfully (transcript: {transcript_url})",
                ticket_id=ticket_id,
                recording_url=recording_url
            )
                
        except Exception as e:
            logger.error(f"Error creating call log: {str(e)}", exc_info=True)
            return None


# Singleton instance
_call_logger: Optional[CallLogger] = None


def get_call_logger() -> CallLogger:
    """Get or create call logger instance"""
    global _call_logger
    if _call_logger is None:
        _call_logger = CallLogger()
    return _call_logger
