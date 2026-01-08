# Acharya - Quick Start Guide

## 🚀 Setup Instructions

### 1. Prerequisites

Make sure you have the following installed:
- Python 3.10 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### 2. Clone and Setup

```bash
cd Skill-Marg
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 3. Download spaCy Model

```bash
python -m spacy download en_core_web_sm
```

### 4. Configure Environment

1. Copy `.env.example` to `.env`:
```bash
copy .env.example .env
```

2. Edit `.env` and add your API keys:
```env
# Required
GEMINI_API_KEY=your_gemini_api_key
ELEVENLABS_API_KEY=your_elevenlabs_key
ELEVENLABS_VOICE_ID=your_voice_id

# Database
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password

# Email
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Optional (for job market data)
ADZUNA_APP_ID=your_adzuna_id
ADZUNA_APP_KEY=your_adzuna_key
```

### 5. Setup MySQL Database

```sql
CREATE DATABASE acharya_db;
```

### 6. Initialize Database

```bash
python scripts/init_db.py
```

### 7. Populate Knowledge Base (Optional)

```bash
python scripts/populate_kb.py
```

### 8. Test Components

```bash
python scripts/test_components.py
```

### 9. Run the Application

```bash
python main.py
```

The API will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## 📖 Usage Examples

### Example 1: Start a Profiling Conversation

```python
import requests

# Start conversation
response = requests.post("http://localhost:8000/api/conversation/start", json={
    "student_name": "John Doe",
    "student_email": "john@example.com",
    "conversation_type": "profiling"
})

session_id = response.json()["session_id"]
print(response.json()["message"])

# Continue conversation
response = requests.post("http://localhost:8000/api/conversation/continue", json={
    "session_id": session_id,
    "message": "I recently built a web app using React and Python Flask",
    "use_voice": False
})

print(response.json()["message"])
```

### Example 2: Upload Audio for Transcription

```python
import requests

with open("audio.wav", "rb") as f:
    files = {"audio_file": f}
    response = requests.post(
        "http://localhost:8000/api/voice/upload",
        files=files,
        data={"language": "en"}
    )

print(response.json()["text"])
```

### Example 3: Generate Career Roadmap

```python
import requests

response = requests.post("http://localhost:8000/api/roadmap/generate", json={
    "student_id": 1,
    "career_goal": "Software Engineer",
    "current_level": "beginner",
    "target_level": "professional",
    "timeline_months": 12
})

roadmap = response.json()
print(f"Roadmap generated! Download at: {roadmap['pdf_url']}")
```

### Example 4: Career Simulation

```python
import requests

# Start simulation
response = requests.post("http://localhost:8000/api/simulation/start", json={
    "student_id": 1,
    "career_role": "Product Manager",
    "scenario_type": "meeting"
})

simulation = response.json()
print(f"Scenario: {simulation['scenario']}")

# Submit response
response = requests.post("http://localhost:8000/api/simulation/respond", json={
    "simulation_id": simulation["simulation_id"],
    "student_response": "I would first gather all stakeholders..."
})

feedback = response.json()
print(f"Score: {feedback['score']}")
print(f"Feedback: {feedback['feedback']}")
```

## 🎯 Key Features

### 1. Voice-First Interaction
- Upload audio files for transcription
- Get voice responses (text-to-speech)
- Real-time microphone recording

### 2. Intelligent Profiling
- Conversational interviews instead of forms
- Automatic skill extraction using NER
- Personality trait analysis

### 3. Real-Time Industry Data
- Job market trends
- Salary information
- In-demand skills
- Top hiring companies

### 4. Career Simulations
- Roleplay scenarios
- Real-time feedback
- Scoring system
- Multiple scenario types

### 5. Personalized Roadmaps
- AI-generated career plans
- Month-by-month milestones
- Learning resources
- Project recommendations
- PDF export

## 🔧 Advanced Configuration

### Using Different Whisper Models

In `backend/core/asr.py`, change the model size:
```python
asr_engine = ASREngine(model_size="small")  # tiny, base, small, medium, large
```

### Customizing Voice Settings

For ElevenLabs, customize voice in API calls:
```python
voice_settings = {
    "stability": 0.5,
    "similarity_boost": 0.75,
    "style": 0.5
}
```

### Adding More Career Knowledge

Edit `scripts/populate_kb.py` to add more career documents to the knowledge base.

## 🐛 Troubleshooting

### Issue: "No module named 'whisper'"
```bash
pip install openai-whisper
```

### Issue: "spaCy model not found"
```bash
python -m spacy download en_core_web_sm
```

### Issue: "PyAudio installation failed"
Windows:
```bash
pip install pipwin
pipwin install pyaudio
```

### Issue: "Database connection failed"
- Verify MySQL is running
- Check credentials in `.env`
- Ensure database `chanakya_db` exists

### Issue: "ElevenLabs API error"
- Verify API key is correct
- Check your ElevenLabs account has credits
- Fallback to pyttsx3 will activate automatically

## 📚 API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🎓 Next Steps

1. **Customize Prompts**: Edit prompts in `backend/core/llm.py`
2. **Add More Scenarios**: Extend simulation types in `backend/api/simulation.py`
3. **Enhance Knowledge Base**: Add more career data in `scripts/populate_kb.py`
4. **Build Frontend**: Create a React UI (see frontend folder structure)
5. **Deploy**: Use Docker, AWS, or Azure for production

## 🤝 Support

For issues or questions:
1. Check the logs in `logs/chanakya.log`
2. Review API documentation at `/docs`
3. Test individual components with `scripts/test_components.py`

Happy mentoring! 🎉
