#!/usr/bin/env python3
"""
Test script to verify ticket creation functionality.
"""

import sys
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Test database module
def test_database_import():
    """Test that database module can be imported"""
    try:
        logger.info("Testing database module import...")
        from agent.database import get_ticket_database
        logger.info("✓ Database module imported successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to import database module: {e}")
        return False

# Test API client
def test_api_client():
    """Test that API client can be initialized"""
    try:
        logger.info("Testing API client initialization...")
        from agent.ticket_api_client import TicketAPIClient
        from config.settings import get_settings
        
        settings = get_settings()
        client = TicketAPIClient(settings)
        logger.info(f"✓ API client initialized with base URL: {client.base_url}")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to initialize API client: {e}")
        return False

# Test ticket creation
def test_ticket_creation():
    """Test creating a ticket"""
    try:
        logger.info("Testing ticket creation...")
        from agent.database import get_ticket_database
        
        db = get_ticket_database()
        logger.info("Testing save_ticket method...")
        
        result = db.save_ticket(
            job_number="EMP12345",
            password="test_password",
            department="IT Support",
            title="Test Ticket",
            description="This is a test ticket to verify the system is working correctly",
            priority="medium"
        )
        
        if result:
            ticket_id = result.get("id") or result.get("ticket_id") or result.get("reference_number", "unknown")
            logger.info(f"✓ Ticket created successfully with ID: {ticket_id}")
            logger.info(f"Full response: {result}")
            return True
        else:
            logger.error("✗ Ticket creation returned empty response")
            return False
            
    except Exception as e:
        logger.error(f"✗ Ticket creation failed: {e}", exc_info=True)
        return False

# Test models
def test_models():
    """Test that all required models are available"""
    try:
        logger.info("Testing models import...")
        from agent.models import TicketData, PriorityLevel
        logger.info("✓ Models imported successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to import models: {e}")
        return False

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("Testing HR Ticket Agent - Ticket Creation Flow")
    logger.info("=" * 60)
    
    tests = [
        ("Database Module", test_database_import),
        ("Models Import", test_models),
        ("API Client", test_api_client),
        ("Ticket Creation", test_ticket_creation),
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\n{test_name}:")
        logger.info("-" * 40)
        result = test_func()
        results.append((test_name, result))
    
    logger.info("\n" + "=" * 60)
    logger.info("Test Summary:")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info(f"\nTotal: {passed}/{total} tests passed")
    logger.info("=" * 60)
    
    sys.exit(0 if passed == total else 1)
