<div align="center">

# Restaurant Agent - Multi-Turn AI Ordering System

**A multi-turn AI restaurant ordering state machine built with LangGraph, Groq LLM inference, Pydantic inventory checks, and FastAPI**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-State%20Machine-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend%20API-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM%20Brain-F55036?style=for-the-badge&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Chat%20UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)

</div>

---

![Restaurant Agent System Architecture](Restaurant-Agent.jpg)

> **Live Deployments:**
> * **Interactive API Documentation:** [restaurant-agent-oarq.onrender.com/docs](https://restaurant-agent-oarq.onrender.com/docs)
> * **Streamlit Chat Application:** [restaurants-agents.streamlit.app](https://restaurants-agents.streamlit.app/)

---

## Verified scope and validation

- **Functional / data scope:** The [LangGraph flow](app/graph.py) defines **5 explicit workflow nodes** for user input, LLM, order confirmation, cooking and serving.
- **Automated validation:** 10 pytest tests passed; 3 were skipped ([GitHub Actions run, 2026-12-18](https://github.com/Shashank17singh/Restaurant-Agent/actions/runs/50376145302), commit `b64d983`). No measured statement or branch coverage percentage was verified.
- **Measurement limits:** This is an ordering simulation. No live restaurant volume, measured completion rate, or request-latency benchmark was verified.

## Overview

Restaurant Agent is an autonomous conversational ordering agent powered by LangGraph state machines and Groq LLM inference. It manages complex, multi-turn dialogues, extracts customer menu requests into structured Pydantic schemas, verifies dish availability against real-time inventory, and simulates kitchen pipeline lifecycles (order confirmation, cooking, and delivery) with integrated fault tolerance and customer confirmation loops.

---

## Architecture Overview

```mermaid
graph TD
    subgraph "Client Interface"
    A[User Chat / Streamlit UI]
    end

    subgraph "FastAPI & Graph State"
    B(FastAPI Endpoint) -->|MemorySaver| C{LangGraph State}
    C --> D[LLM Brain Node]
    end

    subgraph "Agent Tool Nodes"
    D -->|Check Inventory| E(Order Confirm Node)
    D -->|Prepare Food| F(Cook Node)
    D -->|Deliver Food| G(Serve Node)
    end

    subgraph "Failure Handling"
    E -.->|Partial/Unavailable| D
    F -.->|Cook Failed| D
    G -.->|Serve Failed| D
    end

    classDef io fill:#f9f0ff,stroke:#8a2be2,stroke-width:2px,color:#000;
    classDef core fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#000;
    classDef logic fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#000;

    class A io;
    class B,C,D core;
    class E,F,G logic;
```

---

## Features

| Feature | Description |
| ------- | ----------- |
| **Structured Order Extraction** | Uses Groq structured outputs via Pydantic to parse dish selections, quantities, dietary specifications, and user intent |
| **Stateful LangGraph Workflow** | Manages conversational order state using `MemorySaver`, supporting multi-turn memory and human-in-the-loop validation |
| **Inventory Verification** | Validates requested items dynamically against active menu dictionaries; handles partial orders by seeking customer confirmation |
| **Kitchen Fault Tolerance** | Simulates real-world kitchen preparation retries and exception routing across cooking and delivery stages |
| **Modular Serving Stack** | Decoupled architecture pairing a FastAPI REST backend on Render with an interactive Streamlit UI |

---

## Technology Stack

| Component | Technologies |
| :-------- | :----------- |
| **Agent Framework** | `LangGraph`, `LangChain` |
| **LLM Inference** | `Groq` API |
| **Schema Validation** | `Pydantic`, `Pydantic-Settings` |
| **API & Backend** | `FastAPI`, `Uvicorn` |
| **Frontend UI** | `Streamlit` |
| **Testing & Quality** | `pytest`, `ruff` |
| **Packaging & Containers** | `uv`, `Docker` |

---

## Project Structure

```
Restaurant-Agent/
├── app/
│   ├── config.py           # Environment and settings configuration
│   ├── graph.py            # LangGraph workflow nodes, edges, and state transitions
│   ├── main.py             # FastAPI service and chat endpoints
│   └── models.py           # Pydantic schemas for orders, dishes, and responses
├── tests/
│   └── test_scenarios.py   # Multi-turn order scenario test suite
├── streamlit_app.py        # Streamlit conversational interface
├── Dockerfile              # Production container build definition
├── pyproject.toml          # uv dependency management specification
├── render.yaml             # Render deployment configuration
└── README.md
```

---

## Setup and Installation

### Prerequisites

- Python 3.11+
- A [Groq API key](https://console.groq.com/keys)
- [`uv`](https://docs.astral.sh/uv/) installed

### 1. Clone the repository

```bash
git clone https://github.com/Shashank17singh/Restaurant-Agent.git
cd Restaurant-Agent
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_api_key_here
```

### 4. Start the backend API

```bash
uv run uvicorn app.main:app --port 8000 --reload
```

Interactive Swagger documentation is available at `http://localhost:8000/docs`.

### 5. Start the chat interface

In a separate terminal:

```bash
uv run streamlit run streamlit_app.py
```

---

## Running the Tests

Execute automated test scenarios:

```bash
uv run pytest
```

Run static code analysis and linting:

```bash
uv run ruff check .
```

---

## Deployment

The application includes a production Docker container running as an unprivileged user:

```bash
docker build -t restaurant-agent .
docker run -p 8000:8000 -e GROQ_API_KEY=your_key restaurant-agent
```

Live deployments:
- **API Documentation:** [restaurant-agent-oarq.onrender.com/docs](https://restaurant-agent-oarq.onrender.com/docs)
- **Chat Interface:** [restaurants-agents.streamlit.app](https://restaurants-agents.streamlit.app/)

---

## Operational Considerations & Limitations

- **State Persistence Architecture**: Conversational state is tracked in-memory via `MemorySaver` for single-instance deployments; distributed multi-node production clusters require a shared Redis or PostgreSQL checkpoint store.
- **Catalog Synchronization**: Food and beverage catalogs are configured via structured domain specifications; enterprise retail POS integration can be attached via real-time inventory webhooks.

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
