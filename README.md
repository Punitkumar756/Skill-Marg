# Acharya - AI Career Mentoring Assistant

An intelligent voice-powered career mentor that helps students discover their career paths through conversational AI.

## 🎯 Core Architecture

### Three Main Senses:
- **Ear (ASR)**: Speech-to-Text using OpenAI Whisper
- **Brain (LLM + RAG)**: Gemini Pro API with Retrieval-Augmented Generation
- **Voice (TTS)**: Human-like text-to-speech using ElevenLabs

## 🚀 Features

1. **Student Profiling & Interest Mapping**
   - Vocal interview instead of forms
   - Named Entity Recognition (NER) to extract skills
   - Automated profile building

2. **Industry Integration**
   - Real-time job market data via APIs
   - Salary trends and demand analysis
   - Location-specific insights

3. **Career Simulation**
   - Roleplay scenarios for different careers
   - Real-time feedback and scoring
   - Practical skill assessment

4. **Roadmap & Portfolio Builder**
   - Auto-generated PDF career roadmaps
   - Personalized learning paths
   - Email delivery system

## 🛠 Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Logic/Brain | Gemini Pro API | Reasoning and conversation |
| Voice Input | OpenAI Whisper | Accurate speech recognition |
| Voice Output | ElevenLabs | Human-like voice synthesis |
| Database | MySQL | User profiles and analytics |
| Backend | FastAPI | High-performance API server |
| PDF Generation | ReportLab | Career roadmap PDFs |
| NER | spaCy | Skill extraction from speech |

## 📋 Prerequisites

- Python 3.10+
- MySQL 8.0+
- Node.js 16+ (for frontend)
- API Keys:
  - Google Gemini API
  - ElevenLabs API
  - Job Market APIs (Adzuna, JobsPikr, or LinkedIn)

## 🔧 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Skill-Marg
```

2. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. Initialize database:
```bash
python scripts/init_db.py
```

6. Run the application:
```bash
python main.py
```

## 🌐 API Endpoints

- `POST /api/voice/upload` - Upload audio for processing
- `POST /api/conversation/start` - Start new mentoring session
- `POST /api/conversation/continue` - Continue conversation
- `GET /api/student/profile/{id}` - Get student profile
- `POST /api/simulation/start` - Start career simulation
- `GET /api/roadmap/generate/{id}` - Generate PDF roadmap

## 📁 Project Structure

```
Skill-Marg/
├── backend/
│   ├── api/              # FastAPI routes
│   ├── core/             # Core components (ASR, TTS, LLM)
│   ├── models/           # Database models
│   ├── services/         # Business logic
│   └── utils/            # Utility functions
├── frontend/             # React UI (optional)
├── data/                 # Training data and resources
├── scripts/              # Setup and utility scripts
├── tests/                # Test suites
└── docs/                 # Documentation

```

## 🔒 Security

- All API keys stored in environment variables
- Database credentials encrypted
- HTTPS enforced in production
- Rate limiting on API endpoints

## 📝 License

MIT License

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for details.

## 📧 Contact

For questions or support, reach out to [your-email@example.com]
