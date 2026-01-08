"""
Script to populate initial knowledge base for RAG
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.core.llm import get_brain
from loguru import logger


# Sample career knowledge documents
CAREER_KNOWLEDGE = [
    """
    Software Engineer Career Path:
    A software engineer designs, develops, and maintains software applications.
    
    Required Skills:
    - Programming languages (Python, Java, JavaScript)
    - Data structures and algorithms
    - Version control (Git)
    - Database management (SQL, NoSQL)
    - Problem-solving and debugging
    
    Career Progression:
    1. Junior Developer (0-2 years)
    2. Mid-level Developer (2-5 years)
    3. Senior Developer (5-8 years)
    4. Tech Lead / Architect (8+ years)
    
    Average Salary in India:
    - Junior: ₹3-6 LPA
    - Mid-level: ₹8-15 LPA
    - Senior: ₹15-30 LPA
    - Tech Lead: ₹25-50 LPA
    """,
    
    """
    Data Scientist Career Path:
    Data scientists analyze complex data to help organizations make better decisions.
    
    Required Skills:
    - Python, R programming
    - Machine learning algorithms
    - Statistics and mathematics
    - Data visualization (Tableau, PowerBI)
    - SQL and big data technologies
    
    Career Progression:
    1. Data Analyst (0-2 years)
    2. Data Scientist (2-5 years)
    3. Senior Data Scientist (5-8 years)
    4. Lead Data Scientist / ML Engineer (8+ years)
    
    Average Salary in India:
    - Analyst: ₹4-8 LPA
    - Data Scientist: ₹10-18 LPA
    - Senior: ₹18-35 LPA
    - Lead: ₹30-60 LPA
    """,
    
    """
    Product Manager Career Path:
    Product managers drive product strategy, development, and launch.
    
    Required Skills:
    - Product strategy and roadmap
    - User research and analysis
    - Communication and presentation
    - Technical understanding
    - Project management
    - Business acumen
    
    Career Progression:
    1. Associate Product Manager (0-2 years)
    2. Product Manager (2-5 years)
    3. Senior Product Manager (5-8 years)
    4. Director of Product (8+ years)
    
    Average Salary in India:
    - APM: ₹6-12 LPA
    - PM: ₹15-25 LPA
    - Senior PM: ₹25-45 LPA
    - Director: ₹40-80 LPA
    """,
    
    """
    UX/UI Designer Career Path:
    UX/UI designers create intuitive and visually appealing user interfaces.
    
    Required Skills:
    - Design tools (Figma, Adobe XD, Sketch)
    - User research and testing
    - Wireframing and prototyping
    - Visual design principles
    - HTML/CSS basics
    - Communication skills
    
    Career Progression:
    1. Junior Designer (0-2 years)
    2. UX/UI Designer (2-5 years)
    3. Senior Designer (5-8 years)
    4. Design Lead / Director (8+ years)
    
    Average Salary in India:
    - Junior: ₹3-6 LPA
    - Designer: ₹6-12 LPA
    - Senior: ₹12-25 LPA
    - Lead: ₹20-40 LPA
    """,
    
    """
    DevOps Engineer Career Path:
    DevOps engineers bridge development and operations teams.
    
    Required Skills:
    - Linux/Unix systems
    - CI/CD pipelines
    - Cloud platforms (AWS, Azure, GCP)
    - Containers and orchestration (Docker, Kubernetes)
    - Infrastructure as Code (Terraform, Ansible)
    - Scripting (Python, Bash)
    
    Career Progression:
    1. Junior DevOps Engineer (0-2 years)
    2. DevOps Engineer (2-5 years)
    3. Senior DevOps Engineer (5-8 years)
    4. DevOps Architect / SRE (8+ years)
    
    Average Salary in India:
    - Junior: ₹4-8 LPA
    - DevOps: ₹8-16 LPA
    - Senior: ₹16-30 LPA
    - Architect: ₹25-50 LPA
    """
]


def populate_knowledge_base():
    """Populate vector store with career knowledge."""
    try:
        logger.info("Initializing knowledge base...")
        
        brain = get_brain()
        brain.initialize_vector_store(documents=CAREER_KNOWLEDGE)
        
        logger.info("✓ Knowledge base populated successfully!")
        logger.info(f"Indexed {len(CAREER_KNOWLEDGE)} career documents")
        
    except Exception as e:
        logger.error(f"Knowledge base population failed: {e}")
        raise


if __name__ == "__main__":
    populate_knowledge_base()
