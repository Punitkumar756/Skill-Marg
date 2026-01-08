"""
NER (Named Entity Recognition) Module
Extracts skills, technologies, and career-related entities from text
"""

import spacy
from typing import Dict, List, Set
from loguru import logger

# Predefined skill categories and keywords
TECH_SKILLS = {
    "languages": ["python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "ruby", "php", "swift", "kotlin"],
    "frameworks": ["react", "angular", "vue", "django", "flask", "fastapi", "spring", "express", "nestjs", "next.js", "nuxt"],
    "databases": ["mysql", "postgresql", "mongodb", "redis", "elasticsearch", "cassandra", "oracle", "sql server"],
    "cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible"],
    "tools": ["git", "jenkins", "github actions", "gitlab ci", "jira", "confluence", "vscode", "intellij"],
    "ai_ml": ["tensorflow", "pytorch", "scikit-learn", "keras", "pandas", "numpy", "opencv", "nlp"]
}

SOFT_SKILLS = [
    "leadership", "communication", "teamwork", "problem solving", "critical thinking",
    "creativity", "adaptability", "time management", "collaboration", "presentation",
    "analytical", "strategic thinking", "emotional intelligence", "conflict resolution"
]

INTEREST_KEYWORDS = {
    "development": ["coding", "programming", "development", "building", "creating"],
    "design": ["design", "ui", "ux", "visual", "creative", "graphics"],
    "data": ["data", "analytics", "statistics", "insights", "visualization"],
    "management": ["managing", "leading", "organizing", "planning", "coordinating"],
    "research": ["research", "investigation", "exploration", "discovery", "innovation"]
}


class NERExtractor:
    """Extract skills and interests using spaCy and pattern matching."""
    
    def __init__(self):
        """Initialize NER extractor."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract various entities from text.
        
        Args:
            text: Input text
            
        Returns:
            Dict with categorized entities
        """
        text_lower = text.lower()
        
        entities = {
            "technical_skills": self._extract_tech_skills(text_lower),
            "soft_skills": self._extract_soft_skills(text_lower),
            "interests": self._extract_interests(text_lower),
            "organizations": [],
            "technologies": []
        }
        
        # Use spaCy for additional entity extraction
        if self.nlp:
            doc = self.nlp(text)
            entities["organizations"] = [
                ent.text for ent in doc.ents if ent.label_ == "ORG"
            ]
            
        return entities
    
    def _extract_tech_skills(self, text: str) -> List[str]:
        """Extract technical skills from text."""
        found_skills = set()
        
        for category, skills in TECH_SKILLS.items():
            for skill in skills:
                if skill in text:
                    found_skills.add(skill)
        
        return list(found_skills)
    
    def _extract_soft_skills(self, text: str) -> List[str]:
        """Extract soft skills from text."""
        found_skills = set()
        
        for skill in SOFT_SKILLS:
            if skill in text:
                found_skills.add(skill)
        
        return list(found_skills)
    
    def _extract_interests(self, text: str) -> List[str]:
        """Extract career interests from text."""
        found_interests = set()
        
        for interest_area, keywords in INTEREST_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    found_interests.add(interest_area)
                    break
        
        return list(found_interests)
    
    def extract_from_conversation(self, messages: List[Dict[str, str]]) -> Dict:
        """
        Extract entities from entire conversation.
        
        Args:
            messages: List of conversation messages with 'role' and 'content'
            
        Returns:
            Aggregated extracted entities
        """
        all_text = " ".join([
            msg["content"] for msg in messages 
            if msg["role"] == "user"
        ])
        
        return self.extract_entities(all_text)


# Global NER instance
_ner_extractor = None


def get_ner_extractor() -> NERExtractor:
    """Get global NER extractor instance."""
    global _ner_extractor
    if _ner_extractor is None:
        _ner_extractor = NERExtractor()
    return _ner_extractor
