# AI Planner — All-in-One Project Planner

An intelligent project planning tool powered by **Google ADK** and **Groq LLM** that automatically detects what you want to build and routes it through a specialized multi-agent workflow to generate a complete, actionable plan.

---

## What It Does

You describe your project in plain English. The system classifies it into one of 6 workflow types and runs a tailored multi-agent pipeline that asks the right questions, recommends tech stacks, and produces a detailed plan.

| Workflow | Triggered By | Output |
|----------|-------------|--------|
| **Website** | "build a website", "landing page", "web app" | Requirements, dev plan, design, SEO, content strategy |
| **AI/ML** | "machine learning", "AI model", "neural network" | Strategy, implementation roadmap, cost analysis, learning guide |
| **Chatbot** | "chatbot", "conversational AI", "chat bot" | Fully functional HTML chatbot with Groq API integration |
| **RAG** | "RAG", "document retrieval", "knowledge base" | Chunking strategy, embedding selection, tech stack, pipeline plan |
| **Simple Task** | "how to", "recipe", "tutorial" | Step-by-step instructions |
| **Generic** | Everything else | Comprehensive project plan |

---

## Architecture

```
Frontend (React + Vite)
        │
        │  REST API
        ▼
Backend (FastAPI)
        │
        ├── WorkflowClassifier  ──► keyword matching → LLM fallback
        │
        ├── /plan               ──► classify → return questions (layer 1)
        ├── /plan-with-answers  ──► layer 2 questions / chunking / tech stacks
        ├── /proceed-chunking-embedding
        ├── /proceed-tech-stack
        └── /execute-rag-with-pdfs
                │
                ▼
        GoogleADKAgent
                │
        ┌───────┼───────────────────┐
        ▼       ▼                   ▼
   Website   AI/ML Workflow      RAG Workflow
   Workflow  (parallel agents)   (pipeline builder)
        │
   5 parallel agents:
   Requirements, DevPlan,
   Design, SEO, Content
```

---

## Project Structure

```
PlannerAgentADK/
├── Backend/
│   ├── main.py                          # FastAPI app, all endpoints
│   ├── llm_client.py                    # Groq LLM client with caching
│   ├── requirements.txt
│   ├── core/
│   │   ├── agent.py                     # GoogleADKAgent — workflow dispatcher
│   │   ├── workflow_classifier.py       # Keyword + LLM based classifier
│   │   ├── ai_workflow.py               # Parallel AI/ML agent executor
│   │   ├── website_workflow.py          # Parallel website agent executor
│   │   ├── rag_workflow.py              # RAG pipeline executor
│   │   └── rag_pipeline.py             # Context store for agent chaining
│   ├── agents/
│   │   ├── ai/
│   │   │   ├── ai_questions_generator.py        # 2-layer AI project questions
│   │   │   ├── website_questions_generator.py   # 2-layer website questions
│   │   │   ├── chatbot_questions_generator.py   # 2-layer chatbot questions
│   │   │   ├── rag_question_generator.py        # RAG requirements questions
│   │   │   ├── chunking_embedding_generator.py  # Chunking/embedding options
│   │   │   ├── tech_stack_fetcher.py            # Tech stack recommendations (npm/PyPI live versions)
│   │   │   ├── rag_tech_stack_fetcher.py        # RAG-specific tech stacks
│   │   │   ├── architecture_agent.py            # AI strategy & architecture
│   │   │   ├── implementation_agent.py          # AI implementation roadmap
│   │   │   ├── cost_agent.py                    # AI cost analysis
│   │   │   ├── technical_specs_agent.py         # Learning guide & best practices
│   │   │   ├── understanding_agent.py           # User input summarizer
│   │   │   ├── questions_agent.py               # Intelligent Q&A analysis
│   │   │   ├── chatbot_generator.py             # Generates functional HTML chatbot
│   │   │   └── rag_pipeline_builder.py          # RAG implementation plan
│   │   ├── website/
│   │   │   ├── requirements_agent.py    # Business requirements analysis
│   │   │   ├── development_agent.py     # Technical dev plan
│   │   │   ├── design_agent.py          # UI/UX design plan
│   │   │   ├── seo_agent.py             # SEO strategy
│   │   │   └── content_agent.py         # Content strategy
│   │   ├── generic/
│   │   │   └── planning_agent.py        # General project plan
│   │   └── simple/
│   │       └── instructions_agent.py    # Step-by-step instructions
│   └── utils/
│       └── document_parser.py           # PDF/DOCX/TXT parser
├── Frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── hooks/
│   │   │   └── usePlanner.js            # All state & API call logic
│   │   ├── services/
│   │   │   └── api.js                   # API client
│   │   ├── components/
│   │   │   ├── features/
│   │   │   │   ├── GoalInput.jsx              # Main input form
│   │   │   │   ├── QuestionsModal.jsx         # Dynamic question forms
│   │   │   │   ├── ChunkingEmbeddingPopup.jsx # RAG chunking/embedding selector
│   │   │   │   ├── TechStackPopup.jsx         # Tech stack selector
│   │   │   │   ├── PdfUploadPopup.jsx         # PDF upload for RAG
│   │   │   │   └── ResultsDisplay.jsx         # Renders all agent outputs
│   │   │   └── ui/
│   │   │       ├── Button.jsx
│   │   │       └── LoadingIndicator.jsx
│   │   └── utils/
│   │       └── jsonRenderer.jsx         # Recursive JSON → readable UI
│   └── package.json
└── DemoRequirements/
    ├── AI_Chatbot_Requirements.txt
    └── RAG_Legal_System_Requirements.txt
```

---

## Tech Stack

**Backend**
- Python 3.12
- FastAPI + Uvicorn
- Google ADK (`google-adk`)
- Groq API — `llama-3.1-8b-instant`
- PyPDF2, python-docx — document parsing
- NetworkX — agent graph support
- Requests — live npm/PyPI version fetching

**Frontend**
- React 19 + Vite 7
- Plain CSS (brutalist black & white design)

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- A Groq API key — get one free at [console.groq.com](https://console.groq.com)

### Backend

```bash
cd Backend
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### Frontend

```bash
cd Frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

---

## How Each Workflow Works

### Website Workflow
1. User describes website goal
2. **Layer 1 questions** — purpose, audience, features, timeline
3. **Layer 2 questions** — tech level, budget, e-commerce, hosting
4. **Tech stack selection** — 3 recommended stacks with live package versions
5. **5 parallel agents** — Requirements, Dev Plan, Design, SEO, Content

### AI/ML Workflow
1. User describes AI project
2. **Layer 1 questions** — goal, data type, expected output, data availability
3. **Layer 2 questions** — expertise, budget, timeline, deployment
4. **Tech stack selection** — LLM/ML focused stacks
5. **Sequential + parallel agents** — Understanding → Analysis → Tech Stack → Strategy + Roadmap + Cost + Learning Guide

### Chatbot Workflow
1. User describes chatbot
2. **Layer 1 questions** — purpose, users, topics, complexity
3. **Layer 2 questions** — expertise, budget, platform, data
4. **Generates a complete single-file HTML chatbot** with embedded Groq API calls — opens live in a new browser tab

### RAG Workflow
1. User describes RAG/document system
2. **5 questions** — document types, volume, query patterns, update frequency, deployment
3. **Chunking & embedding selection** — 4 chunking strategies, 4 embedding models
4. **RAG tech stack selection** — LangChain, LlamaIndex, ChromaDB, Pinecone, FAISS options
5. **PDF upload** — upload knowledge base documents
6. **RAG pipeline plan** — architecture, implementation phases, code structure, deployment guide

### Simple Task
- Directly generates step-by-step instructions with time estimates, materials, and tips

### Generic
- Generates a full project plan with phases, timeline, resources, and success criteria

---

## Workflow Classification

The classifier uses a 3-step strategy:

1. **Strong keyword matching** — checks primary and secondary keyword lists for website, chatbot, RAG, and AI workflows
2. **Weak keyword matching** — catches simple task patterns (`how to`, `recipe`, `tutorial`)
3. **LLM fallback** — uses `llama-3.1-8b-instant` at `temperature=0.1` for ambiguous inputs

---

## Document Upload

On the main input screen you can upload a **requirements document** (PDF, DOCX, DOC, TXT). Its content is appended to the goal and used throughout the entire workflow for more accurate, context-aware planning.

---

## Demo Requirements

Sample requirement documents are in `DemoRequirements/`:
- `AI_Chatbot_Requirements.txt` — try uploading this with a chatbot goal
- `RAG_Legal_System_Requirements.txt` — try uploading this with a RAG goal
