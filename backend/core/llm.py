"""
LLM Brain Module - Gemini Pro with RAG
Handles conversation, reasoning, and knowledge retrieval
"""

import google.generativeai as genai
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from typing import List, Dict, Optional
from loguru import logger
import json

from config import get_settings

settings = get_settings()

# Configure Gemini API
genai.configure(api_key=settings.gemini_api_key)


class AcharyaBrain:
    """Main AI brain using Gemini Pro with RAG capabilities."""
    
    def __init__(self):
        """Initialize the brain with LLM and vector store."""
        self.model = genai.GenerativeModel(settings.gemini_model)
        self.embeddings = None
        self.vector_store = None
        self.conversation_history: List[Dict] = []
        
        # System prompt for Acharya persona
        self.system_prompt = """You are Acharya, a wise and empathetic AI career mentor. 
Your role is to guide students in discovering their ideal career paths through thoughtful conversation.

Your personality:
- Warm, encouraging, and patient
- Ask insightful questions to understand students deeply
- Provide practical, actionable advice
- Share relevant industry insights
- Use analogies and stories when helpful
- Maintain a conversational, mentor-like tone

Your capabilities:
- Conduct vocal interviews to understand student interests and skills
- Analyze student responses to identify strengths and preferences
- Provide real-time job market insights
- Conduct career simulations and roleplay scenarios
- Generate personalized career roadmaps

Remember:
- Listen more than you speak
- Extract skills and interests from natural conversation
- Be specific with career advice based on market data
- Encourage exploration and growth
"""
        
        logger.info("Acharya Brain initialized with Gemini Pro")
    
    def initialize_vector_store(self, documents: List[str] = None):
        """
        Initialize or load vector store for RAG.
        
        Args:
            documents: Optional list of documents to index
        """
        try:
            logger.info("Initializing vector store for RAG")
            
            self.embeddings = HuggingFaceEmbeddings(
                model_name=settings.embedding_model,
                model_kwargs={'device': 'cpu'}
            )
            
            if documents:
                # Split documents into chunks
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=settings.chunk_size,
                    chunk_overlap=settings.chunk_overlap
                )
                splits = text_splitter.create_documents(documents)
                
                # Create vector store
                self.vector_store = Chroma.from_documents(
                    documents=splits,
                    embedding=self.embeddings,
                    persist_directory=settings.vector_db_path
                )
                logger.info(f"Vector store created with {len(splits)} chunks")
            else:
                # Load existing vector store
                self.vector_store = Chroma(
                    persist_directory=settings.vector_db_path,
                    embedding_function=self.embeddings
                )
                logger.info("Vector store loaded from disk")
                
        except Exception as e:
            logger.warning(f"Vector store initialization failed: {e}")
            self.vector_store = None
    
    def retrieve_context(self, query: str, k: int = 3) -> str:
        """
        Retrieve relevant context from vector store.
        
        Args:
            query: Search query
            k: Number of documents to retrieve
            
        Returns:
            Concatenated context string
        """
        if not self.vector_store:
            return ""
        
        try:
            docs = self.vector_store.similarity_search(query, k=k)
            context = "\n\n".join([doc.page_content for doc in docs])
            return context
        except Exception as e:
            logger.error(f"Context retrieval error: {e}")
            return ""
    
    async def chat(
        self,
        user_message: str,
        use_rag: bool = True,
        conversation_context: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate response to user message.
        
        Args:
            user_message: User's input message
            use_rag: Whether to use RAG for context
            conversation_context: Optional conversation history
            
        Returns:
            AI response text
        """
        try:
            # Build conversation context
            if conversation_context:
                self.conversation_history = conversation_context
            
            # Retrieve relevant context if RAG enabled
            rag_context = ""
            if use_rag and self.vector_store:
                rag_context = self.retrieve_context(user_message)
            
            # Build prompt
            prompt = self._build_prompt(user_message, rag_context)
            
            # Generate response
            logger.info(f"Generating response for: {user_message[:50]}...")
            response = await self._generate_response_async(prompt)
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            return response
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return "I apologize, but I'm having trouble processing that. Could you please rephrase?"
    
    def _build_prompt(self, user_message: str, rag_context: str = "") -> str:
        """
        Build complete prompt with system message, history, and context.
        
        Args:
            user_message: Current user message
            rag_context: Retrieved context from RAG
            
        Returns:
            Complete prompt string
        """
        prompt_parts = [self.system_prompt]
        
        # Add RAG context if available
        if rag_context:
            prompt_parts.append(f"\nRelevant Knowledge:\n{rag_context}\n")
        
        # Add conversation history
        if self.conversation_history:
            prompt_parts.append("\nConversation History:")
            for msg in self.conversation_history[-10:]:  # Last 10 messages
                role = msg["role"].title()
                content = msg["content"]
                prompt_parts.append(f"{role}: {content}")
        
        # Add current message
        prompt_parts.append(f"\nUser: {user_message}")
        prompt_parts.append("\nAssistant:")
        
        return "\n".join(prompt_parts)
    
    async def _generate_response_async(self, prompt: str) -> str:
        """
        Generate response asynchronously.
        
        Args:
            prompt: Complete prompt
            
        Returns:
            Generated response
        """
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            response = await loop.run_in_executor(
                executor,
                self._generate_response_sync,
                prompt
            )
            return response
    
    def _generate_response_sync(self, prompt: str) -> str:
        """
        Generate response synchronously.
        
        Args:
            prompt: Complete prompt
            
        Returns:
            Generated response
        """
        response = self.model.generate_content(prompt)
        return response.text
    
    async def extract_skills_and_interests(self, conversation_text: str) -> Dict:
        """
        Extract skills and interests from conversation using NER and LLM.
        
        Args:
            conversation_text: Full conversation text
            
        Returns:
            Dict with extracted skills, interests, and traits
        """
        extraction_prompt = f"""Analyze the following conversation and extract:
1. Technical skills mentioned (programming languages, tools, frameworks)
2. Soft skills demonstrated or mentioned
3. Career interests and preferences
4. Personality traits observable from the conversation

Conversation:
{conversation_text}

Provide the analysis in JSON format:
{{
    "technical_skills": ["skill1", "skill2", ...],
    "soft_skills": ["skill1", "skill2", ...],
    "interests": ["interest1", "interest2", ...],
    "personality_traits": ["trait1", "trait2", ...],
    "career_preferences": ["preference1", "preference2", ...]
}}
"""
        
        try:
            response = await self._generate_response_async(extraction_prompt)
            
            # Parse JSON response
            # Remove markdown code blocks if present
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            
            extracted_data = json.loads(response.strip())
            logger.info(f"Extracted data: {extracted_data}")
            return extracted_data
            
        except Exception as e:
            logger.error(f"Skill extraction error: {e}")
            return {
                "technical_skills": [],
                "soft_skills": [],
                "interests": [],
                "personality_traits": [],
                "career_preferences": []
            }
    
    def clear_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")


# Global brain instance
_brain: Optional[AcharyaBrain] = None


def get_brain() -> AcharyaBrain:
    """Get global brain instance."""
    global _brain
    if _brain is None:
        _brain = AcharyaBrain()
    return _brain
