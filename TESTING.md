# Acharya - Testing Guide

## 🧪 Testing Your Acharya Installation

This guide walks you through testing all components of your AI career mentoring assistant.

## ✅ Pre-flight Checklist

Before running tests, ensure:
- [ ] Python 3.10+ installed
- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] spaCy model downloaded (`python -m spacy download en_core_web_sm`)
- [ ] MySQL database running
- [ ] `.env` file configured with API keys
- [ ] Database initialized (`python scripts/init_db.py`)

## 🔍 Quick Health Check

### 1. Test Component Loading

```bash
python scripts/test_components.py
```

Expected output:
```
Testing ASR Engine...
✓ ASR Engine initialized

Testing TTS Engine...
✓ TTS Engine working (generated XXXXX bytes)

Testing LLM Brain...
✓ LLM response: A software engineer is a professional...

Testing NER Extractor...
✓ NER extracted: {'technical_skills': ['python', 'react', 'django'], ...}

Testing Job Market Service...
✓ Job trends: XX jobs found
```

### 2. Start the Server

```bash
python main.py
```

Expected output:
```
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
Starting Acharya v1.0.0
Database initialized
Application started on 0.0.0.0:8000
INFO:     Application startup complete.
```

### 3. Test API Health

Open browser: http://localhost:8000

Expected response:
```json
{
  "name": "Acharya",
  "version": "1.0.0",
  "status": "running",
  "message": "Welcome to Acharya - Your AI Career Mentor"
}
```

## 🧪 Manual API Testing

### Using Browser (Swagger UI)

1. Open: http://localhost:8000/docs
2. You should see interactive API documentation
3. Click "Try it out" on any endpoint to test

### Using cURL

#### Test 1: Start Conversation
```bash
curl -X POST "http://localhost:8000/api/conversation/start" \
  -H "Content-Type: application/json" \
  -d '{
    "student_name": "Test User",
    "student_email": "test@example.com",
    "conversation_type": "profiling"
  }'
```

Expected: JSON response with `session_id` and initial greeting

#### Test 2: Continue Conversation
```bash
curl -X POST "http://localhost:8000/api/conversation/continue" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "YOUR_SESSION_ID",
    "message": "I love programming in Python",
    "use_voice": false
  }'
```

Expected: AI response about Python skills

#### Test 3: Create Student
```bash
curl -X POST "http://localhost:8000/api/student/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "current_education": "Bachelor of Technology",
    "degree": "Computer Science",
    "year_of_study": 3
  }'
```

Expected: Student ID and creation confirmation

### Using Python Client

```bash
python example_client.py
```

Follow the interactive prompts.

## 🎯 Feature-Specific Testing

### Test 1: Voice Processing (ASR)

Create a test audio file or use microphone:

```python
import requests

# Test with audio file
with open("test_audio.wav", "rb") as f:
    files = {"audio_file": f}
    response = requests.post(
        "http://localhost:8000/api/voice/upload",
        files=files
    )
    print(response.json())
```

Expected: Transcribed text with confidence score

### Test 2: Text-to-Speech (TTS)

```python
import requests

response = requests.post(
    "http://localhost:8000/api/voice/synthesize",
    json={"text": "Hello, I am Acharya, your AI career mentor."}
)

# Save audio
with open("output.mp3", "wb") as f:
    f.write(response.content)

print("Audio saved to output.mp3")
```

Expected: Audio file created

### Test 3: Student Profiling

```python
import requests

# Start profiling conversation
response = requests.post(
    "http://localhost:8000/api/conversation/start",
    json={
        "student_name": "Alice",
        "student_email": "alice@example.com",
        "conversation_type": "profiling"
    }
)

session_id = response.json()["session_id"]

# Simulate conversation
messages = [
    "I recently built a web application using React and Node.js",
    "I enjoy solving complex algorithmic problems",
    "I'm interested in machine learning and AI"
]

for msg in messages:
    response = requests.post(
        "http://localhost:8000/api/conversation/continue",
        json={
            "session_id": session_id,
            "message": msg
        }
    )
    print(f"\nYou: {msg}")
    print(f"Acharya: {response.json()['message'][:100]}...")
    
    if response.json().get("extracted_data"):
        print(f"Extracted: {response.json()['extracted_data']}")
```

Expected: Skills and interests extracted after several exchanges

### Test 4: Job Market Integration

```python
import requests

response = requests.get(
    "http://localhost:8000/api/conversation/continue",
    json={
        "session_id": "YOUR_SESSION_ID",
        "message": "What's the job market like for Software Engineers in Bangalore?"
    }
)

print(response.json()["message"])
```

Expected: Real-time job market data in response

### Test 5: Career Simulation

```python
import requests

# Start simulation
sim_response = requests.post(
    "http://localhost:8000/api/simulation/start",
    json={
        "student_id": 1,
        "career_role": "Product Manager",
        "scenario_type": "meeting"
    }
)

simulation = sim_response.json()
print(f"Scenario: {simulation['scenario']}")

# Submit response
feedback_response = requests.post(
    "http://localhost:8000/api/simulation/respond",
    json={
        "simulation_id": simulation["simulation_id"],
        "student_response": "I would first understand the technical constraints..."
    }
)

feedback = feedback_response.json()
print(f"\nScore: {feedback['score']}")
print(f"Feedback: {feedback['feedback']}")
```

Expected: Scenario, score, and detailed feedback

### Test 6: Roadmap Generation

```python
import requests

response = requests.post(
    "http://localhost:8000/api/roadmap/generate",
    json={
        "student_id": 1,
        "career_goal": "Full Stack Developer",
        "current_level": "beginner",
        "target_level": "professional",
        "timeline_months": 12
    }
)

roadmap = response.json()
print(f"Roadmap ID: {roadmap['roadmap_id']}")
print(f"Download: http://localhost:8000{roadmap['pdf_url']}")
```

Expected: Roadmap ID and download URL

Download the PDF:
```python
pdf_response = requests.get(f"http://localhost:8000{roadmap['pdf_url']}")
with open("roadmap.pdf", "wb") as f:
    f.write(pdf_response.content)
print("PDF saved!")
```

## 🔬 Automated Testing

### Unit Tests

Create `tests/test_core.py`:

```python
import pytest
from backend.core.ner import get_ner_extractor

def test_ner_skill_extraction():
    ner = get_ner_extractor()
    text = "I know Python, JavaScript, and React"
    result = ner.extract_entities(text)
    
    assert "python" in result["technical_skills"]
    assert "javascript" in result["technical_skills"]
    assert "react" in result["technical_skills"]

def test_ner_interest_extraction():
    ner = get_ner_extractor()
    text = "I love designing user interfaces and creating visual experiences"
    result = ner.extract_entities(text)
    
    assert "design" in result["interests"]
```

Run tests:
```bash
pytest tests/
```

### Integration Tests

Create `tests/test_api.py`:

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["name"] == "Chanakya"

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_start_conversation():
    response = client.post(
        "/api/conversation/start",
        json={
            "student_name": "Test",
            "student_email": "test@example.com"
        }
    )
    assert response.status_code == 200
    assert "session_id" in response.json()
```

## 🐛 Debugging Common Issues

### Issue 1: ASR Not Working

**Symptoms**: Error when uploading audio
**Debug**:
```python
from backend.core.asr import get_asr_engine

asr = get_asr_engine()
print(f"Device: {asr.device}")
print(f"Model: {asr.model_size}")

# Test with a simple audio file
result = asr.transcribe_audio_file("test.wav")
print(result)
```

**Solutions**:
- Ensure audio file is valid WAV/MP3
- Check Whisper model is downloaded
- Verify ffmpeg is installed

### Issue 2: TTS Not Working

**Symptoms**: Error generating speech
**Debug**:
```python
from backend.core.tts import get_tts_engine

tts = get_tts_engine()
print(f"Using ElevenLabs: {tts.use_elevenlabs}")

# Test with simple text
audio = tts.text_to_speech("Test")
print(f"Generated {len(audio)} bytes")
```

**Solutions**:
- Verify ElevenLabs API key
- Check API key has credits
- System will auto-fallback to pyttsx3

### Issue 3: LLM Not Responding

**Symptoms**: No response from AI
**Debug**:
```python
from backend.core.llm import get_brain
import asyncio

async def test():
    brain = get_brain()
    response = await brain.chat("Hello")
    print(response)

asyncio.run(test())
```

**Solutions**:
- Verify Gemini API key
- Check API quota/limits
- Review API key permissions

### Issue 4: Database Connection Failed

**Symptoms**: Cannot connect to MySQL
**Debug**:
```python
from backend.core.database import engine
from sqlalchemy import text

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Database connected!")
except Exception as e:
    print(f"Error: {e}")
```

**Solutions**:
- Verify MySQL is running
- Check credentials in `.env`
- Ensure database exists
- Test connection string

### Issue 5: Job Market API Not Working

**Symptoms**: No job market data
**Debug**:
```python
from backend.services.job_market import get_job_market_service
import asyncio

async def test():
    service = get_job_market_service()
    data = await service.get_job_trends("Software Engineer", "India")
    print(data)
    await service.close()

asyncio.run(test())
```

**Solutions**:
- Check Adzuna API credentials
- Verify API quota
- System provides fallback data if API unavailable

## 📊 Performance Testing

### Load Testing with Locust

Create `locustfile.py`:

```python
from locust import HttpUser, task, between

class AcharyaUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def start_conversation(self):
        self.client.post("/api/conversation/start", json={
            "student_name": "Test User",
            "student_email": "test@example.com"
        })
    
    @task(3)
    def continue_conversation(self):
        # Assumes session created
        self.client.post("/api/conversation/continue", json={
            "session_id": "test-session-id",
            "message": "Hello"
        })
```

Run load test:
```bash
pip install locust
locust -f locustfile.py
```

Open: http://localhost:8089

## ✅ Acceptance Testing Checklist

### Basic Functionality
- [ ] Server starts without errors
- [ ] API documentation accessible at /docs
- [ ] Health check returns healthy status
- [ ] Database connection successful

### Voice Features
- [ ] Audio file upload and transcription works
- [ ] Text-to-speech generates audio
- [ ] Microphone recording works (if testing locally)

### Conversation Features
- [ ] Can start new conversation
- [ ] AI responds appropriately
- [ ] Conversation history maintained
- [ ] Session can be ended

### Student Profiling
- [ ] Student profile created
- [ ] Skills extracted from conversation
- [ ] Interests identified correctly
- [ ] Profile retrievable

### Career Features
- [ ] Job market data retrieved
- [ ] Simulations generate scenarios
- [ ] Feedback provided with scores
- [ ] Roadmaps generated successfully
- [ ] PDF downloads work

### Data Persistence
- [ ] Conversations saved to database
- [ ] Student profiles persist
- [ ] Roadmaps saved correctly
- [ ] Files stored properly

## 🎓 Testing Best Practices

1. **Test incrementally**: Start with basic features
2. **Use realistic data**: Test with actual career scenarios
3. **Check edge cases**: Empty inputs, long texts, special characters
4. **Monitor logs**: Check `logs/chanakya.log` for errors
5. **Test error handling**: Try invalid inputs
6. **Verify cleanup**: Ensure temp files are deleted
7. **Check performance**: Monitor response times
8. **Test concurrency**: Multiple simultaneous users

## 📝 Test Data Examples

### Good Student Responses
```
"I built a full-stack e-commerce platform using React and Django"
"I enjoy analyzing data and creating visualizations"
"I led a team project to develop a mobile app"
"I'm passionate about machine learning and AI"
```

### Career Simulation Responses
```
"I would first gather requirements from all stakeholders"
"I'd prioritize based on business value and technical feasibility"
"I would communicate the delay and propose alternative solutions"
```

## 🔍 Monitoring During Testing

Watch logs in real-time:
```bash
# Windows PowerShell
Get-Content logs/chanakya.log -Wait

# Or use the built-in logging
```

Check database:
```sql
-- View recent conversations
SELECT * FROM conversations ORDER BY started_at DESC LIMIT 10;

-- View students
SELECT * FROM students;

-- View simulations
SELECT * FROM career_simulations;
```

## 🎉 Success Criteria

Your Acharya installation is working correctly if:
- ✅ All component tests pass
- ✅ Server starts without errors
- ✅ API endpoints respond correctly
- ✅ Voice features work (ASR & TTS)
- ✅ AI provides contextual responses
- ✅ Skills are extracted accurately
- ✅ Simulations provide feedback
- ✅ Roadmaps generate with PDFs
- ✅ Data persists correctly
- ✅ No critical errors in logs

---

**Happy Testing! 🧪**

If you encounter issues not covered here, check:
- logs/chanakya.log
- API documentation at /docs
- PROJECT_SUMMARY.md for architecture details
