from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.company import Company, Department
from app.schemas.company import (
    CompanyCreate, CompanyResponse, CompanyWithDepartments,
    DepartmentCreate, DepartmentResponse
)
from app.utils.logger import logger

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.post("", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(company_data: CompanyCreate, db: Session = Depends(get_db)):
    """Create a new company"""
    try:
        # Check if company already exists
        existing_company = db.query(Company).filter(Company.name == company_data.name).first()
        if existing_company:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Company already exists")
        
        db_company = Company(
            name=company_data.name,
            description=company_data.description
        )
        db.add(db_company)
        db.commit()
        db.refresh(db_company)
        logger.info(f"Company created: ID={db_company.id}, Name={db_company.name}")
        return db_company
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating company: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("", response_model=list[CompanyWithDepartments])
async def list_companies(db: Session = Depends(get_db)):
    """Get all companies with their departments"""
    try:
        companies = db.query(Company).all()
        logger.info(f"Retrieved {len(companies)} companies")
        return companies
    except Exception as e:
        logger.error(f"Error listing companies: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{company_id}", response_model=CompanyWithDepartments)
async def get_company(company_id: int, db: Session = Depends(get_db)):
    """Get company with departments by ID"""
    try:
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching company {company_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/{company_id}/departments", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(
    company_id: int,
    dept_data: DepartmentCreate,
    db: Session = Depends(get_db)
):
    """Create a new department for a company"""
    try:
        # Verify company exists
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        
        # Check if department already exists in this company
        existing_dept = db.query(Department).filter(
            Department.company_id == company_id,
            Department.name == dept_data.name
        ).first()
        if existing_dept:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department already exists")
        
        db_department = Department(
            name=dept_data.name,
            company_id=company_id,
            description=dept_data.description
        )
        db.add(db_department)
        db.commit()
        db.refresh(db_department)
        logger.info(f"Department created: ID={db_department.id}, Name={db_department.name}, Company={company_id}")
        return db_department
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating department: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{company_id}/departments", response_model=list[DepartmentResponse])
async def get_company_departments(company_id: int, db: Session = Depends(get_db)):
    """Get all departments for a company"""
    try:
        # Verify company exists
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        
        departments = db.query(Department).filter(Department.company_id == company_id).all()
        logger.info(f"Retrieved {len(departments)} departments for company {company_id}")
        return departments
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching departments: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
