"""
Career Roadmap API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path
from loguru import logger

from backend.core.database import get_db
from backend.core.llm import get_brain
from backend.models.models import CareerRoadmap, Student
from backend.services.pdf_generator import get_roadmap_generator
from backend.services.job_market import get_job_market_service
from config import get_settings

settings = get_settings()
router = APIRouter()


class RoadmapGenerateRequest(BaseModel):
    student_id: int
    career_goal: str
    current_level: str = "beginner"
    target_level: str = "professional"
    timeline_months: int = 12


@router.post("/generate")
async def generate_roadmap(
    request: RoadmapGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a personalized career roadmap.
    
    Args:
        request: Roadmap generation request
        db: Database session
        
    Returns:
        Generated roadmap details
    """
    try:
        # Get student
        student = db.query(Student).filter(Student.id == request.student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Get job market data
        job_service = get_job_market_service()
        market_data = await job_service.get_job_trends(
            request.career_goal,
            location="India"
        )
        
        # Generate roadmap content using AI
        brain = get_brain()
        
        roadmap_prompt = f"""Create a detailed career roadmap for a student.

Student Profile:
- Current Skills: {student.skills}
- Interests: {student.interests}
- Career Preferences: {student.career_preferences}

Career Goal: {request.career_goal}
Current Level: {request.current_level}
Target Level: {request.target_level}
Timeline: {request.timeline_months} months

Job Market Data:
- Current Job Count: {market_data.get('job_count')}
- Average Salary: ₹{market_data.get('avg_salary', 'N/A')}
- Top Skills Required: {', '.join(market_data.get('top_skills', [])[:5])}
- Demand Trend: {market_data.get('demand_trend')}

Generate a JSON roadmap with:
1. Monthly milestones (title, deliverables, skills to learn)
2. Learning resources (title, type, platform, description)
3. 3-5 project ideas (title, difficulty, duration, description, skills)
4. Skill development priorities

Format as valid JSON."""
        
        roadmap_content = await brain.chat(roadmap_prompt, use_rag=True)
        
        # Parse roadmap content (simplified - in production, use structured output)
        import json
        try:
            # Try to extract JSON from response
            if "```json" in roadmap_content:
                json_str = roadmap_content.split("```json")[1].split("```")[0]
            elif "```" in roadmap_content:
                json_str = roadmap_content.split("```")[1].split("```")[0]
            else:
                json_str = roadmap_content
            
            roadmap_data = json.loads(json_str.strip())
        except:
            # Fallback structure
            roadmap_data = {
                "milestones": [
                    {
                        "month": i,
                        "title": f"Month {i} Milestone",
                        "deliverables": "As per detailed plan"
                    }
                    for i in range(1, request.timeline_months + 1)
                ],
                "learning_resources": [],
                "projects": []
            }
        
        # Create roadmap record
        roadmap = CareerRoadmap(
            student_id=request.student_id,
            career_goal=request.career_goal,
            current_level=request.current_level,
            target_level=request.target_level,
            timeline_months=request.timeline_months,
            milestones=roadmap_data.get("milestones", []),
            learning_resources=roadmap_data.get("learning_resources", []),
            projects=roadmap_data.get("projects", []),
            status="draft"
        )
        
        db.add(roadmap)
        db.commit()
        db.refresh(roadmap)
        
        # Generate PDF
        pdf_filename = f"roadmap_{roadmap.id}_{student.id}.pdf"
        pdf_path = Path(settings.pdf_output_dir) / pdf_filename
        
        generator = get_roadmap_generator()
        
        student_data = {
            "name": student.name,
            "email": student.email,
            "skills": student.skills or {},
            "interests": student.interests or []
        }
        
        roadmap_pdf_data = {
            "career_goal": request.career_goal,
            "current_level": request.current_level,
            "target_level": request.target_level,
            "timeline_months": request.timeline_months,
            "milestones": roadmap_data.get("milestones", []),
            "learning_resources": roadmap_data.get("learning_resources", []),
            "projects": roadmap_data.get("projects", [])
        }
        
        pdf_file = generator.generate_roadmap(
            student_data,
            roadmap_pdf_data,
            str(pdf_path)
        )
        
        # Update roadmap with PDF path
        roadmap.pdf_path = str(pdf_path)
        db.commit()
        
        logger.info(f"Generated roadmap {roadmap.id} for student {request.student_id}")
        
        return {
            "roadmap_id": roadmap.id,
            "career_goal": request.career_goal,
            "timeline_months": request.timeline_months,
            "pdf_url": f"/api/roadmap/{roadmap.id}/download",
            "milestones_count": len(roadmap_data.get("milestones", [])),
            "resources_count": len(roadmap_data.get("learning_resources", [])),
            "projects_count": len(roadmap_data.get("projects", []))
        }
        
    except Exception as e:
        logger.error(f"Error generating roadmap: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{roadmap_id}")
async def get_roadmap(
    roadmap_id: int,
    db: Session = Depends(get_db)
):
    """
    Get roadmap details.
    
    Args:
        roadmap_id: Roadmap ID
        db: Database session
        
    Returns:
        Roadmap details
    """
    roadmap = db.query(CareerRoadmap).filter(CareerRoadmap.id == roadmap_id).first()
    
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found")
    
    return {
        "id": roadmap.id,
        "student_id": roadmap.student_id,
        "career_goal": roadmap.career_goal,
        "current_level": roadmap.current_level,
        "target_level": roadmap.target_level,
        "timeline_months": roadmap.timeline_months,
        "milestones": roadmap.milestones,
        "learning_resources": roadmap.learning_resources,
        "projects": roadmap.projects,
        "status": roadmap.status,
        "pdf_url": f"/api/roadmap/{roadmap.id}/download" if roadmap.pdf_path else None,
        "created_at": roadmap.created_at
    }


@router.get("/{roadmap_id}/download")
async def download_roadmap_pdf(
    roadmap_id: int,
    db: Session = Depends(get_db)
):
    """
    Download roadmap PDF.
    
    Args:
        roadmap_id: Roadmap ID
        db: Database session
        
    Returns:
        PDF file
    """
    roadmap = db.query(CareerRoadmap).filter(CareerRoadmap.id == roadmap_id).first()
    
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found")
    
    if not roadmap.pdf_path or not Path(roadmap.pdf_path).exists():
        raise HTTPException(status_code=404, detail="PDF not found")
    
    return FileResponse(
        roadmap.pdf_path,
        media_type="application/pdf",
        filename=f"career_roadmap_{roadmap.id}.pdf"
    )
