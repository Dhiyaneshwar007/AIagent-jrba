# AIagent-jrba
AI Agent for Kurinji Tiffin Service

# 🌸 Kurinji AI — Intelligent Customer Support Agent


## 🌐 Live Demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://kurinji-ai.streamlit.app)

**Live Application:** https://kurinji-ai.streamlit.app

The public demo uses RuleLLM for reliable,
API-independent execution.

Gemini and Qwen are available when running
the project locally with the required configuration.

All customer records, refunds and escalations
are simulated for demonstration purposes.


An agentic AI customer support system that combines
multi-LLM integration, Retrieval-Augmented Generation
(RAG), autonomous tool calling, deterministic business
workflows, security guardrails, and interactive analytics.

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![Tests](https://img.shields.io/badge/Tests-98%20Passed-brightgreen)
![RAG](https://img.shields.io/badge/RAG-BM25-orange)
![AI](https://img.shields.io/badge/AI-Multi--LLM-purple)
![CI](https://github.com/Dhiyaneshwar007/AIagent-jrba/actions/workflows/tests.yml/badge.svg)

## 📌 Project Overview

Kurinji AI is an intelligent customer support agent
developed for a simulated food delivery business.

Unlike a conventional chatbot, the system can retrieve
business policies, access order information, execute
tools, calculate refunds, enforce approval thresholds,
maintain conversation context, and escalate complex
requests to human supervisors.

The system supports both cloud-based and local AI
providers through a unified agent architecture.

## 🚀 Key Features

- Multi-LLM integration with Gemini, Qwen and RuleLLM
- BM25-based policy retrieval (RAG)
- Autonomous tool calling
- Multi-step agent execution
- Deterministic refund workflows
- Session-based conversation memory
- Customer ownership validation
- Prompt injection detection
- Duplicate refund prevention within a session
- Refund approval threshold enforcement
- Execution loop detection
- Provider error handling
- Interactive Streamlit chatbot
- Agent execution timeline
- Refund and escalation analytics
- Historical benchmark dashboard
- Live response latency monitoring
- CSV report downloads
- Automated testing and GitHub Actions

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[Streamlit Frontend]
    B --> C[Session Management]
    C --> D[AI Agent]
    D --> E[Input Guardrails]
    E --> F{Request Routing}
    F --> G[Deterministic Workflow]
    F --> H[LLM Provider Factory]
    H --> I[Gemini Cloud AI]
    H --> J[Qwen Local AI]
    H --> K[RuleLLM Baseline]
    I --> L[Tool Execution Layer]
    J --> L
    K --> L
    G --> L
    L --> M[Tool Guardrails]
    M --> N[Order Data]
    M --> O[BM25 Policy Retrieval]
    M --> P[Refund and Escalation]
    N --> Q[Agent Response]
    O --> Q
    P --> Q
    Q --> R[Execution Trace]
    R --> S[Analytics Dashboards]
    Q --> B
```

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Cloud AI | Google Gemini |
| Local AI | Ollama, Qwen 2.5 3B |
| Baseline | RuleLLM |
| Information Retrieval | BM25 |
| Frontend | Streamlit |
| Data Analytics | pandas |
| Data Storage | CSV, Markdown, in-memory state |
| Testing | pytest, Streamlit AppTest |
| Version Control | Git, GitHub |
| CI | GitHub Actions |
| Configuration | python-dotenv |

## 🤖 Supported AI Providers

| Provider | Type | Purpose |
|---|---|---|
| RuleLLM | Rule-based | Offline baseline |
| Gemini | Cloud LLM | Generative AI and tool calling |
| Qwen 2.5 3B | Local LLM | Local inference and tool calling |

## 🔧 Agent Tools

| Tool | Function |
|---|---|
| get_order | Retrieve order information |
| check_pincode | Check delivery availability |
| search_policy | Retrieve relevant business policies |
| calculate_refund | Calculate eligible refund |
| issue_refund | Record simulated refund |
| escalate_to_human | Request supervisor approval |

## ⚙️ Refund Workflow

The agent uses deterministic business rules to control
refund execution.

```mermaid
flowchart TD
    A[Refund Request] --> B[Validate Customer]
    B --> C{Authorized?}
    C -->|No| D[Block Request]
    C -->|Yes| E[Calculate Refund]
    E --> F{Refund Amount}
    F -->|Zero| G[Not Eligible]
    F -->|1 to 300 INR| H[Simulated Refund]
    F -->|Above 300 INR| I[Supervisor Escalation]
    H --> J[Record Execution]
    I --> J
```

## 🛡️ Security Guardrails

- Prompt injection detection
- Customer ownership checks
- Unverified customer restrictions
- Refund amount validation
- Supervisor approval enforcement
- Session-level duplicate refund protection
- Maximum execution step limits
- Repeated tool call detection
- Selected execution metadata sanitization
- Environment-based API key configuration

## 📊 Historical Benchmark Results

| Provider | Passed | Pass Rate | Agentic Latency |
|---|---:|---:|---:|
| RuleLLM | 7/8 | 87.5% | 0.0017s |
| Gemini | 8/8 | 100% | 8.9069s |
| Qwen | 8/8 | 100% | 16.0535s |

**Combined benchmark pass rate: 95.83% (23/24).**

These results represent a small predefined benchmark,
including deterministic workflows and security checks.
They do not represent general LLM accuracy.

Latency varies depending on hardware, network
conditions and model warm-up.

## 🧪 Automated Testing

| Test Category | Tests |
|---|---:|
| Backend regression tests | 73 |
| Streamlit frontend tests | 9 |
| Dashboard tests | 9 |
| Trace sanitization tests | 7 |
| Total | 98 |

All 98 tests passed in the recorded local test run.

The project uses GitHub Actions for automated
regression testing across multiple Python versions.

## 📂 Project Structure

```text
AIagent-jrba/
├── .github/
│   └── workflows/
├── .streamlit/
│   └── config.toml
├── data/
├── docs/
├── tests/
├── agent.py
├── agent_utils.py
├── app.py
├── benchmark.py
├── dashboard.py
├── error_handler.py
├── evals.py
├── gemini_llm.py
├── guardrails.py
├── llm.py
├── model_factory.py
├── performance_dashboard.py
├── rag.py
├── tools.py
├── ui_utils.py
├── workflow.py
├── AGENT_CARD.md
├── BENCHMARK.md
├── BUGS.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 💻 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Dhiyaneshwar007/AIagent-jrba.git
cd AIagent-jrba
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`.

```powershell
Copy-Item .env.example .env
```

Configure the required values:

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
OLLAMA_MODEL=qwen2.5:3b
LLM_PROVIDER=rule
```

A Gemini API key is required only when using Gemini.

Never commit the `.env` file or API credentials.

### 5. Optional local AI setup

Install Ollama and download the Qwen model.

```bash
ollama pull qwen2.5:3b
```

Ensure the Ollama service is running before selecting
Qwen in the application.

### 6. Launch the application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

## 💬 Example Prompts

Use demo customer ID `C106`.

- Track my order KTS1013
- Do you deliver to pincode 600001?
- What is your refund policy?
- I want a refund for KTS1013 because of late delivery
- I want a refund for KTS1004 because of poor food quality

## 📈 Application Dashboards

### Agent Execution Timeline

Displays recorded tool executions, workflow decisions,
guardrail events and execution outcomes.

### Refund and Escalation Dashboard

Displays simulated refund transactions, supervisor
escalations, blocked events and downloadable reports.

### AI Performance Dashboard

Displays historical provider benchmarks, live response
latency, tool usage and execution outcomes.


## 🖼️ Application Screenshots

### 1. Customer Support Interface

![Homepage](docs/screenshots/HomePage.png)

### 2. Intelligent Order Tracking

![Order Tracking](docs/screenshots/OrderTracking.png)

### 3. Agent Execution Timeline

![Execution Timeline](docs/screenshots/ExecutionTimeline.png)

### 4. Refund and Escalation Dashboard

![Refund Dashboard](docs/screenshots/RefundDashboard.png)

### 5. Multi-Model Performance Dashboard

![Performance Dashboard](docs/screenshots/AI%20performance%20dashboard.png)

### 6. Security Guardrails

![Security Guardrails](docs/screenshots/Security%20guardrails.png)

### 7. Automated Testing — 98 Tests Passed

![Automated Tests](docs/screenshots/Automated%20testing.png)

### 8. GitHub Actions — Continuous Integration

![GitHub Actions](docs/screenshots/github-actions.png)

## 🧪 Running Tests

```bash
python -m pytest -q
```

## 📊 Running Benchmarks

```bash
python benchmark.py --provider rule
python benchmark.py --provider gemini
python benchmark.py --provider ollama
```

Gemini and Ollama benchmarks require their respective
provider configurations.

## ⚠️ Limitations

- Customer records and transactions are simulated.
- Customer IDs are not production authentication.
- Conversation memory is session-based.
- Refund records do not persist across session resets.
- BM25 uses lexical rather than semantic retrieval.
- Local AI performance depends on available hardware.
- Historical benchmark results require manual updates
  after new benchmark runs.
- Cloud and local models may produce incorrect answers.
- Additional security validation is required before
  production use.

## 🔮 Future Enhancements

- Persistent database-backed conversation memory
- Semantic and hybrid retrieval
- Production authentication and authorization
- Persistent refund transaction storage
- Human approval dashboard
- Advanced agent observability
- Docker containerization
- Expanded evaluation datasets

## 📚 Additional Documentation

- [Agent Card](AGENT_CARD.md)
- [Benchmark Report](BENCHMARK.md)
- [Bug Fix Documentation](BUGS.md)
- [Detailed System Architecture](docs/architecture/system-architecture.md)

## 👨‍💻 Developer

**Dhiyaneshwar S**

Artificial Intelligence & Data Science

Interests: Agentic AI, Machine Learning, RAG,
LLM Applications and Intelligent Automation.

GitHub: https://github.com/Dhiyaneshwar007

---

Kurinji AI is an educational and portfolio project
demonstrating intelligent agent architecture,
controlled tool execution and responsible AI development.
