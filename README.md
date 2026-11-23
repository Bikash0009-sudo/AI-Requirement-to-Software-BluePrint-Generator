<div align="center">

# AI Requirement-to-Software BluePrint Generator

**AI-Powered Application Architecture & Blueprint Generator**

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.95+-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=white" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-5.5+-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Vite-5-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square" alt="Pydantic" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="License" />
</p>

Describe your application idea in plain English and **AI Requirement-to-Software BluePrint Generator** automatically generates a complete software blueprint — including architecture, database schema, APIs, workflows, validation reports, and deployment recommendations.

</div>

---

## Problem Statement

Most people know **what** app they want to build, but struggle to design **how** it should work technically:

- How should data be stored?
- Which APIs are needed?
- Who can do what (user roles)?
- How do parts of the system connect?
- What should the build and deploy stack look like?

AI Requirement-to-Software BluePrint Generator closes that gap. You submit a short product description; the system returns a structured, review-ready blueprint you can hand to developers, use in planning meetings, or keep as a reference while building.

---

## What AI Requirement-to-Software BluePrint Generator Generates

| Component | Description |
| --- | --- |
| Intent Analysis | Understands application goals, domain, and target users |
| Features | Extracts key functionality from your description |
| User Roles | Detects actors and permission boundaries |
| Database Design | Generates tables, fields, and constraints |
| APIs | Creates CRUD routes and domain-specific business endpoints |
| Relationships | Maps how entities connect (foreign keys, cardinality) |
| Workflows | Defines step-by-step user journeys with actors |
| Validation Engine | Detects inconsistencies across layers |
| Architecture Recommendations | Suggests frontend, backend, and data technologies |
| Deployment Recommendations | Suggests hosting options per layer |

---

## How It Works

When you enter an application idea, AI Requirement-to-Software BluePrint Generator runs it through a **five-stage pipeline**. Each stage has one job: understand the idea, produce a design, enrich details, validate consistency, and package the final blueprint.

The React dashboard sends your prompt to the FastAPI backend. The backend runs all stages in one request and returns a single JSON document (`spec_id`, intent, design, validation). That same result can be exported as JSON or Markdown for sharing or documentation.

The pipeline works **without an LLM** by default (deterministic, domain-aware generation). Optional LLM integration can enhance stages when API keys are configured.

---

## High-Level Architecture

```mermaid
flowchart TB
    subgraph Client["User"]
        U[Product Owner / Developer]
    end

    subgraph FE["React Frontend"]
        UI[Dashboard · Prompt · Results · Export]
    end

    subgraph BE["FastAPI Backend"]
        API[REST API · Pydantic Models · Spec Cache]
    end

    subgraph PE["Pipeline Engine"]
        S1[Stage 1 · Intent]
        S2[Stage 2 · Design]
        S3[Stage 3 · Schema Enrichment]
        S4[Stage 4 · Validation & Repair]
        S5[Stage 5 · Assembly]
        S1 --> S2 --> S3 --> S4 --> S5
    end

    subgraph OUT["Generated Blueprint"]
        BP[Intent + Design + Validation Report]
    end

    U --> UI
    UI -->|POST /compile/full| API
    API --> PE
    S5 --> BP
    BP --> UI
```

**Why this layout:** The frontend stays thin (display and export only). All generation logic lives in the backend pipeline so the same blueprint can be produced from the UI, API clients, or tests — with one consistent data contract.

---

## Pipeline Overview

### Stage 1 – Intent Extraction

Reads the natural-language prompt and infers the application domain (task manager, e-commerce, hospital, school, CRM, booking, finance, social, or general). It outputs structured intent: app name, features, roles, entities, auth requirements, non-functional requirements, and architecture/deployment suggestions.

### Stage 2 – Design Generation

Turns intent into a full system design: database tables, CRUD and business API endpoints, UI screens, entity relationships, role-based access rules, workflows, and an auth strategy (for example JWT when authentication is required).

### Stage 3 – Schema Enrichment

Adds realistic field types, request/response shapes, and example values to API schemas so the blueprint reads like something you could implement — not empty placeholders.

### Stage 4 – Validation & Repair Engine

Runs cross-layer consistency checks (tables vs APIs vs relationships vs auth). Records issues and warnings, applies safe automatic repairs where possible, and computes a **consistency score** with a breakdown by category.

### Stage 5 – Final Assembly

Combines intent, design, and validation into one `FinalAppConfig` object with a unique `spec_id` and timestamp. The result is cached in memory for export endpoints.

---

## Compiler Pipeline

```mermaid
flowchart TB
    P[Natural Language Prompt]
    I[Intent Extraction]
    D[Design Generation]
    E[Schema Enrichment]
    V[Validation]
    R[Repair Engine]
    F[Final Blueprint]

    P --> I
    I --> D
    D --> E
    E --> V
    V --> R
    R --> F
```

---

## Example Input

```text
Build a task management application where teams can create projects, assign tasks, track deadlines, and collaborate through comments.
```

---

## Example Output

Simplified response shape (full payloads include more tables, endpoints, and UI screens):

```json
{
  "spec_id": "a3f91c2e8b4d...",
  "generated_at": "2026-06-05T12:00:00+00:00",
  "intent": {
    "app_name": "TeamFlow",
    "app_type": "task_manager",
    "core_features": ["task creation", "assignments", "due dates", "comments", "notifications", "projects"],
    "user_roles": ["Admin", "Manager", "Member"],
    "auth_required": true
  },
  "design": {
    "db_tables": [
      { "name": "users", "fields": [{ "name": "id", "type": "uuid" }, { "name": "email", "type": "string" }] },
      { "name": "projects", "fields": [{ "name": "id", "type": "uuid" }, { "name": "owner_id", "type": "uuid" }] },
      { "name": "tasks", "fields": [{ "name": "id", "type": "uuid" }, { "name": "project_id", "type": "uuid" }] }
    ],
    "api_endpoints": [
      { "method": "GET", "path": "/api/tasks", "description": "List tasks" },
      { "method": "POST", "path": "/api/tasks/{id}/assign", "description": "Assign a task to a team member" }
    ],
    "auth_strategy": "jwt"
  },
  "validation": {
    "validation_passed": true,
    "consistency_score": 92.5,
    "issues_found": 0,
    "warnings_found": 1,
    "auto_fixes_applied": 2
  }
}
```

---

## Validation & Repair Engine

A blueprint is only useful if its parts agree with each other. The validation engine checks that database tables, API routes, UI actions, relationships, and authentication settings line up.

**Why validation matters**

- Catches design mistakes before implementation starts
- Gives a measurable quality score for comparing prompts or domains
- Reduces manual review time for recruiters, reviewers, and teams

**Problems it detects**

| Issue type | Example |
| --- | --- |
| Missing tables | API references `orders` but no `orders` table exists |
| Missing APIs | UI action `assign_task` has no matching endpoint |
| Broken relationships | Foreign key points to a non-existent table |
| Auth mismatches | Intent requires login but design uses `auth_strategy: none` |
| Incomplete schemas | Empty fields or duplicate table names |
| Missing CRUD | Entity listed in intent but no standard CRUD routes |

**How automatic repair works**

When a fix is low-risk (for example adding a missing CRUD route or aligning auth strategy with intent), the engine applies it in place and logs what changed. Remaining issues appear in the validation report with severity and suggestions.

---

## Validation Engine Flow

```mermaid
flowchart TB
    GD[Generated Design + Intent]
    VR[Validation Rules]
    ID[Issue Detection]
    AR[Auto Repair]
    CS[Consistency Score]
    FO[Final Output]

    GD --> VR
    VR --> ID
    ID --> AR
    AR --> CS
    CS --> FO
```

---

## Database Design Example (TeamFlow)

For a team task manager prompt, AI Requirement-to-Software BluePrint Generator produces a schema centered on collaboration and ownership:

| Table | Purpose |
| --- | --- |
| **Users** | Accounts with roles (Admin, Manager, Member) and authentication fields |
| **Projects** | Work containers with owner, status, priority, and deadlines |
| **Tasks** | Units of work linked to a project, assignee, and creator |
| **Comments** | Discussion threads attached to tasks |
| **Notifications** | Alerts for assignments, deadlines, and activity |

The full blueprint also includes supporting tables such as **teams** and **team_members** when the domain profile calls for them.

---

## Entity Relationships (TeamFlow)

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
    PROJECTS ||--o{ TASKS : contains
    USERS ||--o{ TASKS : "assigned to"
    TASKS ||--o{ COMMENTS : has
    USERS ||--o{ COMMENTS : writes
    USERS ||--o{ NOTIFICATIONS : receives
```

---

## Technology Stack

### Backend

| Technology | Role |
| --- | --- |
| Python | Core language and pipeline logic |
| FastAPI | HTTP API, routing, OpenAPI docs |
| Pydantic | Typed request/response and stage models |
| Pytest | Automated tests for each pipeline stage |

### Frontend

| Technology | Role |
| --- | --- |
| React | UI components and dashboard |
| TypeScript | Type-safe client models matching backend schemas |
| Vite | Dev server, build tooling, API proxy |

### Development

| Technology | Role |
| --- | --- |
| Git | Version control |
| GitHub | Repository hosting and collaboration |

**Optional:** Anthropic Claude via `backend/llm/` when `ANTHROPIC_API_KEY` is set (deterministic mode works without it).

---

## Project Structure

```text
ai-requirement-to-software-blueprint-generator/
├── backend/
│   ├── main.py                 # FastAPI app, compile and export routes
│   ├── requirements.txt        # Python dependencies
│   ├── models/
│   │   └── schemas.py          # Pydantic models shared across stages
│   ├── pipeline/
│   │   ├── stage1_intent.py    # Intent extraction from prompts
│   │   ├── stage2_design.py      # Tables, APIs, UI, workflows, access rules
│   │   ├── stage3_schemas.py   # Response/request schema enrichment
│   │   ├── stage4_validator.py # Validation and repair engine
│   │   └── stage5_assembly.py  # Final blueprint packaging
│   ├── llm/                    # Optional LLM client factory
│   └── evaluation/             # Evaluation utilities
├── frontend/
│   ├── src/
│   │   ├── pages/              # Dashboard page
│   │   ├── components/         # Prompt, results, validation UI
│   │   ├── services/           # API client for /compile/full
│   │   ├── hooks/              # Compile state management
│   │   └── types/              # TypeScript types mirroring backend models
│   ├── package.json
│   └── vite.config.ts          # Dev server and /compile proxy
├── tests/                      # Pytest suite for pipeline and exports
├── pytest.ini                  # Test and coverage configuration
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Confirms the API is running and returns service version |
| `POST` | `/compile/full` | Runs the full pipeline; body: `{"prompt": "your idea"}` |
| `GET` | `/export/json/{spec_id}` | Returns a previously generated blueprint as JSON |
| `GET` | `/export/markdown/{spec_id}` | Returns the same blueprint as a formatted Markdown document |

Interactive API docs: `http://localhost:8000/docs` (when the backend is running).

**Note:** Export endpoints read from an in-memory cache. Generate a blueprint first with `POST /compile/full`.

---

## Features

### AI Features

- Natural-language intent extraction with domain detection
- Optional LLM-enhanced design and schema enrichment
- Domain profiles for task management, e-commerce, healthcare, education, CRM, booking, finance, and social apps

### Architecture Features

- Normalized database schemas with typed fields
- CRUD plus business-specific API endpoints
- Entity relationship mapping
- UI screen definitions aligned to the domain
- Step-by-step workflows with actor labels
- Role-based access control rules
- Architecture and deployment recommendation blocks

### Validation Features

- Multi-rule consistency engine with scored breakdown
- Automatic low-risk repairs with audit trail
- Structured issues and warnings in the API response

### Frontend Features

- Prompt input and one-click full compilation
- Sectioned blueprint viewer (intent, schema, APIs, workflows)
- Validation report with consistency score meter
- JSON and Markdown export buttons

---

## Screenshots

> Placeholder sections — add images when available.

### Dashboard

`![Dashboard](docs/screenshots/dashboard.png)`

*Prompt input, compile action, and high-level status.*

### Blueprint Output

`![Blueprint Output](docs/screenshots/blueprint-output.png)`

*Generated tables, APIs, and workflows.*

### Validation Report

`![Validation Report](docs/screenshots/validation-report.png)`

*Consistency score, issues, warnings, and auto-fixes.*

### Architecture View

`![Architecture View](docs/screenshots/architecture-view.png)`

*Architecture and deployment recommendations from intent.*

---

## Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm 9+

### Backend

```bash
git clone https://github.com/bhoomika-soni/AI-Requirement-to-Software-BluePrint-Generator.git
cd ai-requirement-to-software-blueprint-generator

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r backend/requirements.txt
pip install pytest

uvicorn backend.main:app --reload
```

API: `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install

cp .env.example .env

npm run dev
```

UI: `http://localhost:5173`

### Optional LLM configuration

```env
ANTHROPIC_API_KEY=your_key_here
LLM_PROVIDER=anthropic
```

### Run tests

```bash
pytest
```

---

## Future Improvements

| Area | Planned enhancement |
| --- | --- |
| AI | Multi-LLM support (OpenAI, Gemini) with provider fallback |
| Platform | Cloud deployment (containerized backend + static frontend) |
| Export | Blueprint export to PDF |
| Visualization | Interactive architecture and ER diagrams in the UI |
| Collaboration | Shared specs, comments, and version history |

---

## Why This Project Matters

Software projects often stall in the **planning** phase — before any code ships. AI Requirement-to-Software BluePrint Generator turns an idea into a concrete technical plan in seconds:

- **Software planning** — clarify scope, entities, and features early
- **System design** — database and API shapes ready for review
- **Architecture generation** — stack and deployment suggestions matched to the domain
- **Productivity** — less time on repetitive discovery documents, more time on building

It does not replace engineering judgment. It produces a strong starting blueprint that teams can refine, implement, or use in interviews and design discussions.

---

## License

This project is licensed under the **MIT License**.

You are free to use, modify, and distribute the software with attribution. See the LICENSE file in the repository for full terms.

---

<div align="center">

**AI Requirement-to-Software BluePrint Generator** — from idea to blueprint in one request.

</div>
