# AI Streaming Chat System (In Progress)

A full-stack AI chat application built to demonstrate production-style software engineering, real-time streaming, and modular AI system design.

## Architecture

**Frontend**
- React + Vite
- Tailwind CSS
- Real-time streaming UI

**Backend**
- FastAPI (Python)
- Async REST APIs
- Streaming responses using generators
- Health check endpoints

**Database**
- SQLite with SQLAlchemy
- Persistent storage for conversations and messages
- Concurrency-safe transaction handling

**AI Layer**
- Abstract LLM gateway
- Mock LLM for development
- Local LLM integration via Ollama
- Swappable design for future cloud providers

## Request Flow

User input → Backend API → AI response streaming → Live UI rendering → Persistent storage

**Backend**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
