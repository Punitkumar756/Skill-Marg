"""
Conversation API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
import uuid
from loguru import logger

from backend.core.database import get_db
from backend.core.llm import get_brain
from backend.core.ner import get_ner_extractor
from backend.core.tts import get_tts_engine
from backend.models.models import Conversation, Student
from backend.services.job_market import get_job_market_service

router = APIRouter()


class StartConversationRequest(BaseModel):
    student_id: Optional[int] = None
    student_name: Optional[str] = None
    student_email: Optional[str] = None
    conversation_type: str = "profiling"  # profiling, simulation, guidance


class MessageRequest(BaseModel):
    session_id: str
    message: str
    use_voice: bool = False


class ConversationResponse(BaseModel):
    session_id: str
    message: str
    audio_url: Optional[str] = None
    extracted_data: Optional[Dict] = None


@router.post("/start", response_model=ConversationResponse)
async def start_conversation(
    request: StartConversationRequest,
    db: Session = Depends(get_db)
):
    """
    Start a new conversation session.
    
    Args:
        request: Conversation start request
        db: Database session
        
    Returns:
        Initial conversation response
    """
    try:
        # Get or create student
        if request.student_id:
            student = db.query(Student).filter(Student.id == request.student_id).first()
            if not student:
                raise HTTPException(status_code=404, detail="Student not found")
        else:
            # Create new student
            student = Student(
                name=request.student_name or "Guest",
                email=request.student_email or f"guest_{uuid.uuid4().hex[:8]}@temp.com"
            )
            db.add(student)
            db.commit()
            db.refresh(student)
        
        # Create conversation session
        session_id = str(uuid.uuid4())
        conversation = Conversation(
            student_id=student.id,
            session_id=session_id,
            conversation_type=request.conversation_type,
            status="active",
            messages=[]
        )
        db.add(conversation)
        db.commit()
        
        # Generate initial greeting
        brain = get_brain()
        
        if request.conversation_type == "profiling":
            initial_message = f"""Hello {student.name}! I'm Acharya, your AI career mentor. 
I'm here to help you discover the perfect career path that aligns with your passions and strengths.

Instead of filling out boring forms, let's have a conversation! Tell me, what's a project or 
accomplishment you're particularly proud of? It could be anything - a school project, 
a personal hobby, or even something you built for fun."""
        elif request.conversation_type == "simulation":
            initial_message = f"""Hi {student.name}! Ready for a career simulation? 
I'll present you with real-world scenarios from your target career, and you'll tell me 
how you'd handle them. This is a great way to practice and get feedback!

What role would you like to simulate today?"""
        else:
            initial_message = f"""Welcome {student.name}! I'm here to answer any questions 
about career paths, industry trends, or provide guidance on your career journey. 
What would you like to know?"""
        
        # Save message
        conversation.messages = [
            {"role": "assistant", "content": initial_message, "timestamp": datetime.now().isoformat()}
        ]
        db.commit()
        
        logger.info(f"Started conversation {session_id} for student {student.id}")
        
        return ConversationResponse(
            session_id=session_id,
            message=initial_message
        )
        
    except Exception as e:
        logger.error(f"Error starting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/continue", response_model=ConversationResponse)
async def continue_conversation(
    request: MessageRequest,
    db: Session = Depends(get_db)
):
    """
    Continue an existing conversation.
    
    Args:
        request: Message request
        db: Database session
        
    Returns:
        AI response
    """
    try:
        # Get conversation
        conversation = db.query(Conversation).filter(
            Conversation.session_id == request.session_id
        ).first()
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Add user message to history
        messages = conversation.messages or []
        messages.append({
            "role": "user",
            "content": request.message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Get AI response
        brain = get_brain()
        response = await brain.chat(
            user_message=request.message,
            use_rag=True,
            conversation_context=[
                {"role": msg["role"], "content": msg["content"]}
                for msg in messages
            ]
        )
        
        # Add AI response to history
        messages.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Extract skills/interests if profiling conversation
        extracted_data = None
        if conversation.conversation_type == "profiling" and len(messages) >= 6:
            # Extract after a few exchanges
            conversation_text = " ".join([msg["content"] for msg in messages])
            extracted_data = await brain.extract_skills_and_interests(conversation_text)
            
            # Update conversation
            conversation.extracted_skills = extracted_data.get("technical_skills", [])
            conversation.extracted_interests = extracted_data.get("interests", [])
            
            # Update student profile
            student = conversation.student
            student.skills = {
                "technical": extracted_data.get("technical_skills", []),
                "soft": extracted_data.get("soft_skills", [])
            }
            student.interests = extracted_data.get("interests", [])
            student.career_preferences = extracted_data.get("career_preferences", [])
            student.personality_profile = {
                "traits": extracted_data.get("personality_traits", [])
            }
        
        # Save conversation
        conversation.messages = messages
        db.commit()
        
        logger.info(f"Conversation {request.session_id} continued")
        
        # Generate voice if requested
        audio_url = None
        if request.use_voice:
            tts_engine = get_tts_engine()
            # Generate audio (implement file storage)
            await tts_engine.text_to_speech_async(response)
            audio_url = "/audio/response.mp3"  # Placeholder
        
        return ConversationResponse(
            session_id=request.session_id,
            message=response,
            audio_url=audio_url,
            extracted_data=extracted_data
        )
        
    except Exception as e:
        logger.error(f"Error continuing conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{session_id}")
async def get_conversation(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get conversation details.
    
    Args:
        session_id: Conversation session ID
        db: Database session
        
    Returns:
        Conversation details
    """
    conversation = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "session_id": conversation.session_id,
        "student_id": conversation.student_id,
        "conversation_type": conversation.conversation_type,
        "status": conversation.status,
        "messages": conversation.messages,
        "extracted_skills": conversation.extracted_skills,
        "extracted_interests": conversation.extracted_interests,
        "started_at": conversation.started_at
    }


@router.post("/{session_id}/end")
async def end_conversation(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    End a conversation session.
    
    Args:
        session_id: Conversation session ID
        db: Database session
        
    Returns:
        Summary of conversation
    """
    conversation = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    conversation.status = "completed"
    conversation.ended_at = datetime.now()
    db.commit()
    
    return {
        "success": True,
        "message": "Conversation ended",
        "session_id": session_id,
        "duration_minutes": (
            (conversation.ended_at - conversation.started_at).total_seconds() / 60
        ) if conversation.ended_at else None
    }
