#!/usr/bin/env python3
"""
Database module for saving tickets to PostgreSQL
"""

import os
from typing import Optional, Dict, Any
from datetime import datetime

try:
    import psycopg2
    from psycopg2 import sql
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False


class TicketDatabase:
    """PostgreSQL database handler for tickets"""
    
    def __init__(self):
        self.host = os.getenv("DB_HOST", "31.97.217.73")
        self.port = os.getenv("DB_PORT", "5432")
        self.database = os.getenv("DB_NAME", "ticket")
        self.user = os.getenv("DB_USER", "husain")
        self.password = os.getenv("DB_PASSWORD", "TT%%oo77")
        self.conn = None
        self.connected = False
    
    def connect(self) -> bool:
        """Establish database connection"""
        if not PSYCOPG2_AVAILABLE:
            print("⚠️  psycopg2 not installed. Install with: pip install psycopg2-binary")
            return False
        
        try:
            self.conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            self.connected = True
            print(f"✅ Connected to database: {self.database}")
            return True
        except psycopg2.Error as e:
            print(f"❌ Database connection failed: {str(e)}")
            self.connected = False
            return False
    
    def create_tables(self) -> bool:
        """Create tickets table if it doesn't exist"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            cursor = self.conn.cursor()
            
            # Create tickets table
            create_table_query = """
            CREATE TABLE IF NOT EXISTS tickets (
                id VARCHAR(50) PRIMARY KEY,
                subject VARCHAR(255) NOT NULL,
                priority VARCHAR(50),
                department VARCHAR(100),
                description TEXT,
                customer_name VARCHAR(255),
                customer_phone VARCHAR(20),
                customer_email VARCHAR(255),
                issue_type VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
            
            cursor.execute(create_table_query)
            self.conn.commit()
            cursor.close()
            print("✅ Tickets table ready")
            return True
            
        except psycopg2.Error as e:
            print(f"❌ Error creating table: {str(e)}")
            return False
    
    def save_ticket(self, ticket_data: Dict[str, Any]) -> bool:
        """Save ticket to database"""
        if not self.connected:
            if not self.connect():
                return False
        
        try:
            cursor = self.conn.cursor()
            
            # Map agent fields to database columns
            # Note: Agent creates string IDs, but DB uses auto-increment
            insert_query = sql.SQL("""
                INSERT INTO tickets 
                (title, department, description, status, priority, 
                 customer_name, phone_number, email, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """)
            
            now = datetime.now()
            values = (
                ticket_data.get("title"),                                           # title
                ticket_data.get("department"),                                      # department
                ticket_data.get("description"),                                     # description
                "Open",                                                             # status (default: Open)
                ticket_data.get("priority"),                                        # priority
                ticket_data.get("customer_name"),                                   # customer_name
                ticket_data.get("customer_phone"),                                  # phone_number
                ticket_data.get("customer_email"),                                  # email
                now,                                                                # created_at
                now                                                                 # updated_at
            )
            
            cursor.execute(insert_query, values)
            self.conn.commit()
            
            # Get the auto-generated ID
            cursor.execute("SELECT lastval()")
            generated_id = cursor.fetchone()[0]
            cursor.close()
            
            print(f"✅ Ticket saved: #{generated_id} - {ticket_data.get('title')}")
            return True
            
        except psycopg2.Error as e:
            print(f"❌ Error saving ticket: {str(e)}")
            self.conn.rollback()
            return False
    
    def get_ticket(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve ticket from database"""
        if not self.connected:
            if not self.connect():
                return None
        
        try:
            cursor = self.conn.cursor()
            
            query = "SELECT * FROM tickets WHERE id = %s"
            cursor.execute(query, (ticket_id,))
            
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, result))
            
            return None
            
        except psycopg2.Error as e:
            print(f"❌ Error retrieving ticket: {str(e)}")
            return None
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.connected = False
            print("🔌 Database connection closed")


# Singleton instance
_db_instance: Optional[TicketDatabase] = None


def get_database() -> TicketDatabase:
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = TicketDatabase()
        _db_instance.connect()
        _db_instance.create_tables()
    return _db_instance
