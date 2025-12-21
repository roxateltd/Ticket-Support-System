"""
Seed script to create sample companies and departments for testing
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal, init_db
from app.models.company import Company, Department
from app.models.user import User  # Import User to initialize relationships
from app.models.ticket import Ticket  # Import Ticket to initialize relationships

def seed_data():
    """Create sample companies and departments"""
    init_db()
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_companies = db.query(Company).count()
        if existing_companies > 0:
            print("Companies already exist. Skipping seed...")
            return
        
        # Create companies
        companies_data = [
            {
                "name": "TechCorp Solutions",
                "description": "A leading technology solutions company",
                "departments": [
                    {"name": "Sales", "description": "Sales and Business Development"},
                    {"name": "Support", "description": "Customer Support Team"},
                    {"name": "Technical", "description": "Technical Support"},
                    {"name": "Billing", "description": "Billing and Invoicing"}
                ]
            },
            {
                "name": "Global Services Inc",
                "description": "International services provider",
                "departments": [
                    {"name": "Sales", "description": "Sales Team"},
                    {"name": "Support", "description": "Support Team"},
                    {"name": "HR", "description": "Human Resources"},
                    {"name": "Operations", "description": "Operations Team"}
                ]
            },
            {
                "name": "StartUp Innovations",
                "description": "Innovative startup company",
                "departments": [
                    {"name": "General", "description": "General Support"},
                    {"name": "Development", "description": "Development Team"},
                    {"name": "Marketing", "description": "Marketing Team"}
                ]
            }
        ]
        
        for company_data in companies_data:
            company = Company(
                name=company_data["name"],
                description=company_data["description"]
            )
            db.add(company)
            db.flush()  # Flush to get the ID
            
            # Add departments
            for dept_data in company_data["departments"]:
                department = Department(
                    name=dept_data["name"],
                    description=dept_data["description"],
                    company_id=company.id
                )
                db.add(department)
            
            print(f"Created company: {company.name}")
        
        db.commit()
        print("\n✅ Seed data created successfully!")
        print(f"Created {len(companies_data)} companies with their departments")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding data: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
