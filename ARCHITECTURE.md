# Acharya - System Architecture

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  Web Browser  │  Mobile App  │  Voice Interface  │  API Client  │
└────────┬────────────────┬─────────────┬────────────────┬─────────┘
         │                │             │                │
         └────────────────┴─────────────┴────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY (FastAPI)                       │
│                     http://localhost:8000                        │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       MIDDLEWARE LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  • CORS Handling                                                 │
│  • Authentication (JWT)                                          │
│  • Rate Limiting                                                 │
│  • Error Handling                                                │
│  • Logging                                                       │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API ENDPOINTS LAYER                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Conversation │  │    Voice     │  │   Student    │          │
│  │   Routes     │  │   Routes     │  │   Routes     │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                  │
│  ┌──────┴───────┐  ┌──────┴───────┐                             │
│  │  Simulation  │  │   Roadmap    │                             │
│  │   Routes     │  │   Routes     │                             │
│  └──────────────┘  └──────────────┘                             │
│                                                                   │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       CORE AI LAYER                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │                    🎤 ASR ENGINE                       │     │
│  │              (OpenAI Whisper)                          │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Audio file transcription                            │     │
│  │  • Real-time microphone input                          │     │
│  │  • Multi-language support                              │     │
│  │  • Confidence scoring                                  │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │                    🧠 LLM BRAIN                        │     │
│  │          (Google Gemini Pro + RAG)                     │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Conversational AI                                   │     │
│  │  • Context management                                  │     │
│  │  • Skill/interest extraction                           │     │
│  │  • Career guidance                                     │     │
│  │  • Knowledge retrieval (RAG)                           │     │
│  └──────────────┬────────────────────────────────────────┘     │
│                 │                                                │
│                 ├──► Vector Store (ChromaDB)                    │
│                 ├──► Embeddings (HuggingFace)                   │
│                 └──► Career Knowledge Base                      │
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │                    🔊 TTS ENGINE                       │     │
│  │         (ElevenLabs + pyttsx3)                         │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Text-to-speech synthesis                            │     │
│  │  • Voice customization                                 │     │
│  │  • Async audio generation                              │     │
│  │  • Fallback support                                    │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │                    🏷️ NER ENGINE                       │     │
│  │                  (spaCy)                               │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Skill extraction                                    │     │
│  │  • Interest identification                             │     │
│  │  • Technology recognition                              │     │
│  │  • Entity extraction                                   │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SERVICES LAYER                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │              📊 Job Market Service                     │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Adzuna API integration                              │     │
│  │  • LinkedIn API integration                            │     │
│  │  • Salary data aggregation                             │     │
│  │  • Demand trend analysis                               │     │
│  │  • Skills analysis                                     │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │              📄 PDF Generator Service                  │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Career roadmap generation                           │     │
│  │  • Professional PDF formatting                         │     │
│  │  • Charts and tables                                   │     │
│  │  • Custom styling                                      │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │                    MySQL Database                      │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  Tables:                                               │     │
│  │  • students - User profiles                            │     │
│  │  • conversations - Chat sessions                       │     │
│  │  • skills - Skills master data                         │     │
│  │  • careers - Career information                        │     │
│  │  • job_market_data - Market trends                     │     │
│  │  • career_simulations - Simulation results             │     │
│  │  • career_roadmaps - Generated roadmaps                │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
│  ┌───────────────────────────────────────────────────────┐     │
│  │                 File Storage                           │     │
│  ├───────────────────────────────────────────────────────┤     │
│  │  • Audio files (uploads/)                              │     │
│  │  • Generated PDFs (outputs/pdfs/)                      │     │
│  │  • Temp files (temp/)                                  │     │
│  │  • Logs (logs/)                                        │     │
│  └───────────────────────────────────────────────────────┘     │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘


## 🔄 Data Flow Examples

### Example 1: Voice Conversation Flow

```
User speaks
    │
    ▼
[Audio File] ──► ASR Engine ──► [Text]
                                   │
                                   ▼
                            LLM Brain (Gemini)
                                   │
                          ┌────────┴────────┐
                          │                 │
                          ▼                 ▼
                    [RAG Context]    [Conversation History]
                          │                 │
                          └────────┬────────┘
                                   │
                                   ▼
                            [AI Response Text]
                                   │
                                   ▼
                            TTS Engine
                                   │
                                   ▼
                            [Audio Response]
                                   │
                                   ▼
                            User hears response
```

### Example 2: Student Profiling Flow

```
User answers questions
    │
    ▼
Conversation stored ──► NER Engine
    │                       │
    │                       ▼
    │              [Extract skills, interests]
    │                       │
    │                       ▼
    └───────────────► LLM Analysis
                            │
                            ▼
                    [Detailed Profile]
                            │
                            ▼
                    MySQL Database
                            │
                            ▼
                    Student Profile Updated
```

### Example 3: Career Roadmap Generation Flow

```
Request roadmap
    │
    ▼
Get student profile ──► Query job market APIs
    │                           │
    │                           ▼
    │                   [Current market data]
    │                           │
    └───────────┬───────────────┘
                │
                ▼
        LLM Brain (with RAG)
                │
                ▼
    [Generate roadmap JSON]
                │
        ┌───────┴───────┐
        │               │
        ▼               ▼
    Save to DB    PDF Generator
                        │
                        ▼
                [Professional PDF]
                        │
                        ▼
                Email to student
```

### Example 4: Career Simulation Flow

```
Request simulation
    │
    ▼
LLM generates scenario ──► Present to student
                                   │
                                   ▼
                        Student responds (voice/text)
                                   │
                                   ▼
                        ASR (if voice) ──► Text
                                           │
                                           ▼
                                    LLM evaluates
                                           │
                            ┌──────────────┼──────────────┐
                            │              │              │
                            ▼              ▼              ▼
                      [Feedback]      [Score]      [Suggestions]
                            │              │              │
                            └──────────────┴──────────────┘
                                           │
                                           ▼
                                   Save to database
                                           │
                                           ▼
                                   Return to student
```

## 🔌 External Integrations

```
┌─────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  🔮 Google Gemini API                                        │
│     • Natural language understanding                         │
│     • Response generation                                    │
│     • Skill/interest extraction                              │
│                                                               │
│  🎵 ElevenLabs API                                           │
│     • High-quality voice synthesis                           │
│     • Multiple voice options                                 │
│     • Emotional tone control                                 │
│                                                               │
│  🎤 OpenAI Whisper (Local)                                   │
│     • Speech recognition                                     │
│     • Multi-language support                                 │
│     • High accuracy                                          │
│                                                               │
│  💼 Job Market APIs                                          │
│     • Adzuna - Job listings & salaries                       │
│     • LinkedIn - Professional data                           │
│     • JobsPikr - Market insights                             │
│                                                               │
│  📧 Email Service (SMTP)                                     │
│     • Roadmap delivery                                       │
│     • Notifications                                          │
│     • Updates                                                │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 🔐 Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                           │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Layer 1: Network Security                                   │
│  • HTTPS/TLS encryption                                      │
│  • CORS configuration                                        │
│  • Rate limiting                                             │
│                                                               │
│  Layer 2: Authentication                                     │
│  • JWT tokens                                                │
│  • API key validation                                        │
│  • Session management                                        │
│                                                               │
│  Layer 3: Data Security                                      │
│  • Database encryption                                       │
│  • Environment variables                                     │
│  • Secrets management                                        │
│                                                               │
│  Layer 4: Application Security                               │
│  • Input validation                                          │
│  • SQL injection prevention                                  │
│  • XSS protection                                            │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 📊 Scalability Architecture

```
                    ┌─────────────┐
                    │Load Balancer│
                    └──────┬──────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
    ┌────────┐        ┌────────┐        ┌────────┐
    │FastAPI │        │FastAPI │        │FastAPI │
    │Instance│        │Instance│        │Instance│
    │   1    │        │   2    │        │   3    │
    └───┬────┘        └───┬────┘        └───┬────┘
        │                 │                 │
        └─────────────────┼─────────────────┘
                          │
              ┌───────────┴───────────┐
              │                       │
              ▼                       ▼
        ┌──────────┐           ┌──────────┐
        │  MySQL   │           │  Redis   │
        │ Primary  │◄─────────►│  Cache   │
        └────┬─────┘           └──────────┘
             │
             ▼
        ┌──────────┐
        │  MySQL   │
        │ Replica  │
        └──────────┘
```

## 🚀 Deployment Options

### Option 1: Docker (Recommended for Development)
```
Docker Compose
    ├── chanakya-api (FastAPI)
    └── mysql (Database)
```

### Option 2: Cloud Native (Production)
```
Azure/AWS/GCP
    ├── Container Service (App)
    ├── Managed Database
    ├── Blob Storage (Files)
    ├── Key Vault (Secrets)
    └── Load Balancer
```

## 📈 Monitoring & Observability

```
Application Logs ──► Centralized Logging
       │                    │
       ▼                    ▼
   Error Tracking      Log Analysis
       │                    │
       └────────┬───────────┘
                │
                ▼
        Monitoring Dashboard
                │
        ┌───────┼───────┐
        │       │       │
        ▼       ▼       ▼
    Metrics  Alerts  Reports
```

---

This architecture provides:
- ✅ Modularity
- ✅ Scalability
- ✅ Maintainability
- ✅ Security
- ✅ Performance
