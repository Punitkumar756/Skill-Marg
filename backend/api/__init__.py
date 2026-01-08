"""API routes initialization."""

from fastapi import APIRouter

router = APIRouter()

# Import route modules
from .conversation import router as conversation_router
from .voice import router as voice_router
from .student import router as student_router
from .simulation import router as simulation_router
from .roadmap import router as roadmap_router

# Include all routers
router.include_router(conversation_router, prefix="/conversation", tags=["conversation"])
router.include_router(voice_router, prefix="/voice", tags=["voice"])
router.include_router(student_router, prefix="/student", tags=["student"])
router.include_router(simulation_router, prefix="/simulation", tags=["simulation"])
router.include_router(roadmap_router, prefix="/roadmap", tags=["roadmap"])
