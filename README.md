# UniComm Hub

A universal communication and integration hub that connects various services and provides a customizable interface.

## Features

- Unified Communication Interface
- Service Integration (Email, WhatsApp, Slack, Teams, etc.)
- Calendar & Task Management
- AI-Powered Personalization
  - User Behavior Analysis
  - Dynamic Persona Adaptation
  - Customizable Preferences
  - Productivity Pattern Recognition
- MCP (Model Context Protocol) Integration
- Flexible UI System
- Deep AI Integration with OpenRouter.ai and Groq
  - High-performance model inference
  - Automatic fallback between providers
  - Support for latest models (Claude 3, GPT-4 Turbo, Mixtral, etc.)

## Architecture

### Backend (Python/FastAPI)
- Core Integration Engine
- API Gateway
- Authentication & Authorization
- Data Management
- AI Integration Layer
- Plugin System
- MCP Integration

### Frontend (React/TypeScript)
- Modular UI System
- Theme Support
- Service Adapters
- State Management
- UI Plugin System

## Backend Setup

Before setting up the backend, ensure you have Python installed:

1. Check if Python is installed:
```bash
python --version  # or python3 --version
```

If Python is not installed:
- **macOS**: 
  ```bash
  brew install python
  ```
- **Windows**: Download and install from https://www.python.org/downloads/
- **Linux**: 
  ```bash
  sudo apt update && sudo apt install python3
  ```

2. Create a virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
uvicorn main:app --reload
```

The backend will be available at http://localhost:8000

## Frontend Setup

Before setting up the frontend, you need to install Node.js:
1. Download and install Node.js from https://nodejs.org/
2. Verify installation:
```bash
node --version
npm --version
```

Then run:
```bash
cd frontend
npm install
npm start
```

The frontend will be available at http://localhost:3000

## Development

- Backend API documentation will be available at http://localhost:8000/docs
- The backend is configured to accept CORS requests from the frontend
- Make sure both backend and frontend servers are running for full functionality
