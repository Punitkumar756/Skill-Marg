"""
Career Simulation API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from loguru import logger

from backend.core.database import get_db
from backend.core.llm import get_brain
from backend.models.models import CareerSimulation, Student

router = APIRouter()


class SimulationStartRequest(BaseModel):
    student_id: int
    career_role: str
    scenario_type: Optional[str] = "interview"  # interview, meeting, presentation, problem-solving


class SimulationResponseRequest(BaseModel):
    simulation_id: int
    student_response: str


@router.post("/start")
async def start_simulation(
    request: SimulationStartRequest,
    db: Session = Depends(get_db)
):
    """
    Start a career simulation scenario.
    
    Args:
        request: Simulation start request
        db: Database session
        
    Returns:
        Simulation scenario
    """
    try:
        # Verify student exists
        student = db.query(Student).filter(Student.id == request.student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Generate scenario based on role and type
        brain = get_brain()
        
        scenario_prompts = {
            "interview": f"""Generate a realistic interview scenario for a {request.career_role} position. 
Present a challenging interview question that tests both technical knowledge and problem-solving skills.""",
            
            "meeting": f"""Create a realistic team meeting scenario where the student is a {request.career_role}. 
Present a situation that requires decision-making and stakeholder management.""",
            
            "presentation": f"""Design a scenario where the student, as a {request.career_role}, needs to present 
an idea or solution to stakeholders. Describe the context and what they need to present.""",
            
            "problem-solving": f"""Present a real-world problem that a {request.career_role} would face. 
Include relevant constraints and requirements."""
        }
        
        prompt = scenario_prompts.get(request.scenario_type, scenario_prompts["interview"])
        scenario_description = await brain.chat(prompt, use_rag=False)
        
        # Create simulation record
        simulation = CareerSimulation(
            student_id=request.student_id,
            career_role=request.career_role,
            scenario_type=request.scenario_type,
            scenario_description=scenario_description,
            transcript=[
                {
                    "role": "system",
                    "content": scenario_description,
                    "timestamp": datetime.now().isoformat()
                }
            ]
        )
        
        db.add(simulation)
        db.commit()
        db.refresh(simulation)
        
        logger.info(f"Started simulation {simulation.id} for student {request.student_id}")
        
        return {
            "simulation_id": simulation.id,
            "career_role": request.career_role,
            "scenario_type": request.scenario_type,
            "scenario": scenario_description
        }
        
    except Exception as e:
        logger.error(f"Error starting simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/respond")
async def submit_simulation_response(
    request: SimulationResponseRequest,
    db: Session = Depends(get_db)
):
    """
    Submit student response to simulation and get feedback.
    
    Args:
        request: Simulation response request
        db: Database session
        
    Returns:
        AI feedback and score
    """
    try:
        # Get simulation
        simulation = db.query(CareerSimulation).filter(
            CareerSimulation.id == request.simulation_id
        ).first()
        
        if not simulation:
            raise HTTPException(status_code=404, detail="Simulation not found")
        
        # Add student response to transcript
        transcript = simulation.transcript or []
        transcript.append({
            "role": "student",
            "content": request.student_response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Generate AI feedback
        brain = get_brain()
        
        feedback_prompt = f"""You are evaluating a student's response in a career simulation.

Career Role: {simulation.career_role}
Scenario Type: {simulation.scenario_type}
Scenario: {simulation.scenario_description}

Student's Response: {request.student_response}

Provide detailed feedback on:
1. Strengths of the response
2. Areas for improvement
3. Specific suggestions for better handling
4. A mentor score (0-100) with justification

Be constructive, encouraging, and specific."""
        
        feedback = await brain.chat(feedback_prompt, use_rag=False)
        
        # Extract score (simple parsing - in production, use structured output)
        score = 75.0  # Default
        if "score:" in feedback.lower():
            try:
                score_text = feedback.lower().split("score:")[1].split()[0]
                score = float(score_text.strip("()[]{}"))
            except:
                pass
        
        # Update simulation
        simulation.student_response = request.student_response
        simulation.ai_feedback = feedback
        simulation.score = score
        transcript.append({
            "role": "mentor",
            "content": feedback,
            "timestamp": datetime.now().isoformat()
        })
        simulation.transcript = transcript
        
        db.commit()
        
        logger.info(f"Simulation {request.simulation_id} completed with score {score}")
        
        return {
            "simulation_id": simulation.id,
            "feedback": feedback,
            "score": score,
            "career_role": simulation.career_role
        }
        
    except Exception as e:
        logger.error(f"Error processing simulation response: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{simulation_id}")
async def get_simulation(
    simulation_id: int,
    db: Session = Depends(get_db)
):
    """
    Get simulation details.
    
    Args:
        simulation_id: Simulation ID
        db: Database session
        
    Returns:
        Simulation details
    """
    simulation = db.query(CareerSimulation).filter(
        CareerSimulation.id == simulation_id
    ).first()
    
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    return {
        "id": simulation.id,
        "student_id": simulation.student_id,
        "career_role": simulation.career_role,
        "scenario_type": simulation.scenario_type,
        "scenario": simulation.scenario_description,
        "student_response": simulation.student_response,
        "feedback": simulation.ai_feedback,
        "score": simulation.score,
        "transcript": simulation.transcript,
        "created_at": simulation.created_at
    }
