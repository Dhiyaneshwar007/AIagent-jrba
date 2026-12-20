
# Kurinji AI — System Architecture

## 1. Architecture Overview

Kurinji AI uses a modular hybrid agentic architecture
that combines LLM-driven tool execution with
deterministic business workflows.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[Customer] --> B[Streamlit Frontend]
    B --> C[Session Management]
    C --> D[Agent Orchestrator]
    D --> E[Input Guardrails]
    E --> F{Request Routing}

    F -->|Explicit refund request| G[Deterministic Planner]
    F -->|General request| H[Model Factory]

    H --> I[RuleLLM]
    H --> J[Gemini API]
    H --> K[Ollama Qwen]

    I --> L[Tool Guardrails]
    J --> L
    K --> L
    G --> L

    L --> M[Toolbox]

    M --> N[Order Data]
    M --> O[BM25 Policy Retrieval]
    M --> P[Refund Calculator]
    M --> Q[Simulated Refund]
    M --> R[Human Escalation]

    M --> S[Agent Orchestrator]
    S --> T[Final Response]
    S --> U[Execution Trace]

    T --> B
    U --> V[Execution Timeline]
    U --> W[Refund Dashboard]
    U --> X[Performance Analytics]
```

## 3. Agent Execution Sequence

```mermaid
sequenceDiagram
    actor Customer
    participant UI as Streamlit
    participant Agent
    participant Guard as Guardrails
    participant LLM
    participant Tools as Toolbox

    Customer->>UI: Submit request
    UI->>Agent: Forward request
    Agent->>Guard: Validate input

    alt Unsafe request
        Guard-->>Agent: Block request
        Agent-->>UI: Safe refusal
    else Valid general request
        Agent->>LLM: Messages and tool schemas
        loop Until final response or execution limit
            LLM-->>Agent: Tool request
            Agent->>Guard: Validate tool request
            alt Authorized tool
                Agent->>Tools: Execute tool
                Tools-->>Agent: Tool result
            else Unauthorized tool
                Guard-->>Agent: Blocked result
            end
            Agent->>LLM: Return result
        end
        LLM-->>Agent: Final answer
        Agent-->>UI: Answer and execution metadata
    end

    UI-->>Customer: Display response
```

## 4. Deterministic Refund Workflow

```mermaid
flowchart TD
    A[Explicit Refund Request] --> B[Identify Order and Reason]
    B --> C[Validate Customer Ownership]
    C --> D{Authorized?}

    D -->|No| E[Block Request]
    D -->|Yes| F[Calculate Refund]

    F --> G{Refund Amount}

    G -->|Zero| H[Not Eligible]
    G -->|1 to 300 INR| I[Validate Refund]
    G -->|Above 300 INR| J[Escalate to Supervisor]

    I --> K{Duplicate Refund?}
    K -->|Yes| L[Reject Duplicate]
    K -->|No| M[Record Simulated Refund]

    H --> N[Final Response]
    J --> N
    L --> N
    M --> N
```

## 5. Core Components

| Component | Responsibility |
|---|---|
| app.py | Streamlit frontend and session management |
| agent.py | Agent orchestration and execution |
| model_factory.py | AI provider selection |
| gemini_llm.py | Gemini integration |
| llm.py | RuleLLM and Ollama integration |
| rag.py | BM25 policy retrieval |
| tools.py | Business tool implementation |
| guardrails.py | Input and tool security checks |
| workflow.py | Deterministic refund planning |
| error_handler.py | Provider error classification |
| ui_utils.py | Safe execution visualization |
| dashboard.py | Refund and escalation analytics |
| performance_dashboard.py | Benchmark and session metrics |
| benchmark.py | Multi-provider evaluation |

## 6. Security Architecture

- Input-level prompt injection detection
- Customer ownership validation
- Tool argument validation
- Refund amount restrictions
- Supervisor approval threshold
- Duplicate refund protection within a session
- Maximum execution steps
- Repeated tool call detection
- Selected trace metadata sanitization
- Environment-based API credentials

## 7. Data Management

The application uses simulated customer and order
records, Markdown business policies, and in-memory
session state.

No real financial transactions are performed.

## 8. Testing Architecture

The recorded local test suite contains 98 tests:

- 73 backend regression tests
- 9 Streamlit frontend tests
- 9 dashboard tests
- 7 trace sanitization tests

Automated frontend tests use RuleLLM to avoid
external API and local model dependencies.

## 9. Current Limitations

- Customer IDs are simulated identifiers.
- Memory is not database-backed.
- Refund records are not persistent across sessions.
- BM25 retrieval is lexical.
- LLM-generated responses may contain errors.
- Production deployment requires stronger security,
  authentication and persistent storage.
