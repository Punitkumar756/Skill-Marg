"""
Test script to verify all components
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from loguru import logger
import asyncio


async def test_asr():
    """Test ASR module."""
    try:
        from backend.core.asr import get_asr_engine
        
        logger.info("Testing ASR Engine...")
        asr = get_asr_engine()
        logger.info("✓ ASR Engine initialized")
        
    except Exception as e:
        logger.error(f"✗ ASR test failed: {e}")


async def test_tts():
    """Test TTS module."""
    try:
        from backend.core.tts import get_tts_engine
        
        logger.info("Testing TTS Engine...")
        tts = get_tts_engine()
        
        # Test text generation (without playing)
        test_text = "Hello, I am Chanakya, your AI career mentor."
        audio = await tts.text_to_speech_async(test_text)
        
        logger.info(f"✓ TTS Engine working (generated {len(audio)} bytes)")
        
    except Exception as e:
        logger.error(f"✗ TTS test failed: {e}")


async def test_llm():
    """Test LLM module."""
    try:
        from backend.core.llm import get_brain
        
        logger.info("Testing LLM Brain...")
        brain = get_brain()
        
        response = await brain.chat("What is a software engineer?", use_rag=False)
        logger.info(f"✓ LLM response: {response[:100]}...")
        
    except Exception as e:
        logger.error(f"✗ LLM test failed: {e}")


async def test_ner():
    """Test NER module."""
    try:
        from backend.core.ner import get_ner_extractor
        
        logger.info("Testing NER Extractor...")
        ner = get_ner_extractor()
        
        test_text = "I love programming in Python and building web apps with React and Django."
        entities = ner.extract_entities(test_text)
        
        logger.info(f"✓ NER extracted: {entities}")
        
    except Exception as e:
        logger.error(f"✗ NER test failed: {e}")


async def test_job_market():
    """Test job market service."""
    try:
        from backend.services.job_market import get_job_market_service
        
        logger.info("Testing Job Market Service...")
        service = get_job_market_service()
        
        trends = await service.get_job_trends("Software Engineer", "India")
        logger.info(f"✓ Job trends: {trends.get('job_count', 'N/A')} jobs found")
        
        await service.close()
        
    except Exception as e:
        logger.error(f"✗ Job Market test failed: {e}")


async def main():
    """Run all tests."""
    logger.info("=" * 60)
    logger.info("Acharya - Component Test Suite")
    logger.info("=" * 60)
    
    await test_asr()
    await test_tts()
    await test_llm()
    await test_ner()
    await test_job_market()
    
    logger.info("=" * 60)
    logger.info("Test suite completed!")
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
