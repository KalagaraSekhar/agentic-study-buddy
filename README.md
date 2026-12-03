# Agentic Study Buddy

### An AI-powered personalized learning companion built with NVIDIA Nemotron and NVIDIA NeMo Fabric.

Agentic Study Buddy is a web-based AI learning platform designed to make learning more personalized and interactive. It combines an AI study assistant, persistent memory, study-planning workflows, quizzes and learning analytics in one application.

The goal is to go beyond a conventional chatbot and create an intelligent learning companion that can support users throughout their learning journey.

---

## Project Showcase

**Explore the live application:**  
https://agentic-study-buddy-frontend.vercel.app

**Watch the project presentation:**  
[▶ Watch the Agentic Study Buddy Showcase Video](https://youtu.be/pLS95HluMqo)

**Source Code:**  
https://github.com/KalagaraSekhar/agentic-study-buddy

---

## Key Features

### 1. AI Chat — Intelligent Study Assistant

An AI-powered conversational assistant that helps users explore concepts, ask questions and receive learning support.

![AI Chat](Neon AI Chat Assistant Card.png)

### 2. Persistent Memory — Context-Aware Learning

A persistent memory subsystem designed to retain relevant user context, preferences, study history and past conversations, allowing the assistant to use previously stored information.

![Persistent Memory](Persistent Memory Dashboard.png)

### 3. Intelligent Quizzes — Practice and Improve

A quiz experience supporting topic-based practice, difficulty selection, question generation and evaluation to help learners test their understanding.

![Quizzes](Neon Green Quiz Dashboard.png)

### 4. Learning Analytics — Track Your Progress

A performance dashboard that helps learners review their learning activity and understand their progress through visual insights.

![Learning Analytics](Real-Time Learning Insights Dashboard.png)

---

## System Architecture

The application follows a frontend-to-backend architecture with an agent orchestration layer connected to the NVIDIA Nemotron API.

![Agentic Study Buddy System Architecture](Agentic Study Buddy Architecture.png)

### High-Level Request Flow

```text
                  USER
                    |
                    v
          React + Vite Frontend
                    |
              HTTP / JSON
                    |
                    v
             FastAPI Backend
                 /api/v1
                    |
                    v
              Agent Service
                    |
                    v
             NVIDIA NeMo Fabric
                    |
                    v
            NVIDIA Nemotron API
             Model Inference

        Application Persistence
                    |
                    v
                 SQLite

Deployment:
    Frontend  → Vercel
    Backend   → Railway
```

SQLite is used by the current application modules for persistence.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| AI Model | NVIDIA Nemotron |
| Agent Framework | NVIDIA NeMo Fabric |
| Agent Integration | Deep Agents Adapter |
| Backend | Python, FastAPI, Pydantic |
| Frontend | React.js, Vite, React Router |
| Styling | Tailwind CSS |
| AI Integration | LangChain Core |
| Database | SQLite |
| 3D Experience | Three.js, React Three Fiber, Drei |
| Animations | Framer Motion |
| Analytics Visualization | Recharts |
| HTTP Client | Axios |
| Deployment | Vercel, Railway |
| Version Control | Git, GitHub |

---

## Repository Structure

```text
agentic-study-buddy/
│
├── api/
│   ├── FastAPI application
│   ├── routes
│   ├── schemas
│   └── services
│
├── agent/
│   └── Agent-related modules
│
├── study_buddy/
│   └── Learning and agent modules
│
├── frontend/
│   ├── React application
│   ├── components
│   ├── pages
│   └── services
│
├── tests/
│   └── Automated Python tests
│
├── docs/
│   └── assets/
│       ├── ai-chat.png
│       ├── persistent-memory.webp
│       ├── quizzes.webp
│       ├── learning-analytics.webp
│       └── system-architecture.webp
│
├── first_agent.py
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

Make sure you have:

- Python 3.12 recommended
- Node.js and npm
- An NVIDIA API key with access to the configured Nemotron model

### 1. Clone the Repository

```bash
git clone https://github.com/KalagaraSekhar/agentic-study-buddy.git

cd agentic-study-buddy
```

### 2. Configure Environment Variables

Create a `.env` file in the project root.

```env
NVIDIA_API_KEY=your_nvidia_api_key
JWT_SECRET_KEY=your_long_random_secret
```

**Security:** Never commit your `.env` file or expose API keys, JWT secrets or other credentials in public repositories.

### 3. Set Up the Backend

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / WSL:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI backend:

```bash
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Backend API documentation:

http://127.0.0.1:8000/docs

### 4. Set Up the Frontend

Open another terminal:

```bash
cd frontend
npm ci
npm run dev
```

The Vite development server normally starts at:

http://localhost:5173

Configure the frontend API base URL using the environment variable supported by the frontend configuration.

---

## Testing

Run the backend automated tests:

```bash
pytest -q
```

---

## Deployment

The project uses the following deployment setup:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Railway |
| AI Inference | NVIDIA Nemotron API |
| Source Code | GitHub |

**Live Application:**  
https://agentic-study-buddy-frontend.vercel.app

Deployment and third-party service availability depend on their respective configurations and service status.

---

## Engineering Challenges and Learnings

Building Agentic Study Buddy involved working across multiple layers of an AI application:

- Integrating NVIDIA Nemotron through the NVIDIA API.
- Connecting NVIDIA NeMo Fabric with the agent execution workflow.
- Building and integrating a FastAPI backend with a React frontend.
- Implementing persistent memory functionality.
- Working with application database initialization and persistence.
- Debugging API connectivity and deployment issues.
- Bringing learning workflows and analytics into one application.

The project provided practical experience in agentic AI development, API integration, full-stack engineering, application deployment and debugging.

---

## Future Scope

Potential areas for further development include:

- More advanced personalized learning workflows.
- Expanded memory retrieval and context management.
- Additional learning analytics and progress insights.
- More assessment types and learning tools.
- Improved production monitoring, security and scalability.

---

## Security Notes

Before deploying your own instance publicly:

- Use strong, unique secrets.
- Configure CORS for trusted origins.
- Review authentication and authorization.
- Apply appropriate API rate limits and usage controls.
- Protect user data and isolate user-specific records.
- Configure database backups and monitoring.
- Publish appropriate Privacy Policy and Terms of Service.

---

## Author

**Kalagara Purna Venkata Sekhar**

Computer Science & Engineering | AI & Full-Stack Development

- GitHub: https://github.com/KalagaraSekhar
- LinkedIn: www.linkedin.com/in/purna-venkata-sekhar-kalagara-099885348

---

## License

No license has been added to this repository yet. Unless a license is added, normal copyright restrictions apply to reuse and redistribution.

---

**Agentic Study Buddy — Building a more personalized learning experience with Agentic AI.**
