"""
Student API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from loguru import logger

from backend.core.database import get_db
from backend.models.models import Student

router = APIRouter()


class StudentCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    current_education: Optional[str] = None
    degree: Optional[str] = None
    year_of_study: Optional[int] = None
    university: Optional[str] = None


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    current_education: Optional[str] = None
    degree: Optional[str] = None
    year_of_study: Optional[int] = None
    university: Optional[str] = None


@router.post("/")
async def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new student profile.
    
    Args:
        student_data: Student information
        db: Database session
        
    Returns:
        Created student
    """
    try:
        # Check if email already exists
        existing = db.query(Student).filter(Student.email == student_data.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        student = Student(**student_data.dict())
        db.add(student)
        db.commit()
        db.refresh(student)
        
        logger.info(f"Created student: {student.id}")
        
        return {
            "id": student.id,
            "name": student.name,
            "email": student.email,
            "created_at": student.created_at
        }
        
    except Exception as e:
        logger.error(f"Error creating student: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{student_id}")
async def get_student_profile(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Get student profile.
    
    Args:
        student_id: Student ID
        db: Database session
        
    Returns:
        Student profile
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return {
        "id": student.id,
        "name": student.name,
        "email": student.email,
        "phone": student.phone,
        "education": {
            "current": student.current_education,
            "degree": student.degree,
            "year": student.year_of_study,
            "university": student.university
        },
        "skills": student.skills,
        "interests": student.interests,
        "career_preferences": student.career_preferences,
        "personality_profile": student.personality_profile,
        "created_at": student.created_at,
        "updated_at": student.updated_at
    }


@router.put("/{student_id}")
async def update_student_profile(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    """
    Update student profile.
    
    Args:
        student_id: Student ID
        student_data: Updated information
        db: Database session
        
    Returns:
        Updated student
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Update fields
    for field, value in student_data.dict(exclude_unset=True).items():
        setattr(student, field, value)
    
    db.commit()
    db.refresh(student)
    
    logger.info(f"Updated student: {student_id}")
    
    return {"success": True, "message": "Profile updated"}


@router.get("/{student_id}/conversations")
async def get_student_conversations(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all conversations for a student.
    
    Args:
        student_id: Student ID
        db: Database session
        
    Returns:
        List of conversations
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    conversations = [
        {
            "session_id": conv.session_id,
            "type": conv.conversation_type,
            "status": conv.status,
            "started_at": conv.started_at,
            "ended_at": conv.ended_at,
            "message_count": len(conv.messages or [])
        }
        for conv in student.conversations
    ]
    
    return conversations


@router.get("/{student_id}/roadmaps")
async def get_student_roadmaps(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all career roadmaps for a student.
    
    Args:
        student_id: Student ID
        db: Database session
        
    Returns:
        List of roadmaps
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    roadmaps = [
        {
            "id": roadmap.id,
            "career_goal": roadmap.career_goal,
            "timeline_months": roadmap.timeline_months,
            "status": roadmap.status,
            "created_at": roadmap.created_at,
            "pdf_path": roadmap.pdf_path
        }
        for roadmap in student.roadmaps
    ]
    
    return roadmaps
