# 🕸️ LangGraph Multi-Agent — Autonomous Multi-Agent Orchestration System

## Stateful Supervisor Routing, Multi-Agent Collaboration & Gradio/FastAPI Studio

An autonomous multi-agent orchestration platform built with LangGraph, LangChain, FastAPI, and Gradio that coordinates specialized AI agents across distinct domains—including cryptocurrency analytics, Sri Lankan travel planning, YouTube intelligence, and conversational workflows—under stateful graph routing.

The system combines:

- Stateful multi-agent graph orchestration (`langgraph-implementation/`, `langgraph-multi-agent/multi_agent_system/`)
- Specialized domain agents & FastAPI microservices (`crypto_analysis_api/`, `Fast-api-chat-bot/`, `ceylon_travel_agent.py`, `fastapi_youtube_video_analyzer.py`)
- Interactive multi-agent web interface built with Gradio (`gradio_app.py`, `main.py`)

---

# 📌 Project Overview

Complex user requests often span multiple knowledge domains and toolsets where a single monolithic prompt struggles due to:

- Context overload when mixing unrelated tools (finance, travel, video analysis, general chat)
- Lack of stateful handoffs and conditional routing between specialized sub-agents
- Inconsistent output structures across multi-step agent collaborations
- Difficulty testing individual agent nodes alongside an integrated user interface

This system solves multi-domain reasoning by decomposing tasks across dedicated specialist agents coordinated by a LangGraph state graph.

The multi-agent intelligence is powered by:

- LangGraph multi-agent state graphs & supervisor routing (`langgraph-implementation/`, `langgraph-multi-agent/multi_agent_system/`)
- Modular FastAPI backend services (`crypto_analysis_api/`, `Fast-api-chat-bot/`)
- Structured LLM output pipelines (`llm_calling_with_structured_output.py`, `my_first_agent.py`)
- Interactive Gradio web application (`gradio_app.py`)

---

# 🎯 Project Objectives

The objectives of this system are:

- Orchestrate multiple specialized AI agents using LangGraph stateful workflows
- Dynamically route incoming user queries to the most appropriate domain agent
- Combine specialized microservices (`crypto_analysis_api/`, `Fast-api-chat-bot/`) with standalone Python agents
- Enforce structured, predictable responses via `llm_calling_with_structured_output.py`
- Provide an intuitive Gradio interface (`gradio_app.py`) for real-time multi-agent interaction

---

# 🧠 Multi-Agent & Graph Architecture

## Core Orchestration Engine

### LangGraph Supervisor + Specialized Sub-Agents

The system uses a modular LangGraph multi-agent architecture because:

- Isolates domain expertise into dedicated, maintainable sub-agents (`ceylon_travel_agent.py`, `crypto_analysis_api/`, `fastapi_youtube_video_analyzer.py`)
- Maintains shared conversation and execution state across agent transitions
- Supports conditional branching, multi-step delegation, and response synthesis
- Exposes multi-agent workflows cleanly through Gradio (`gradio_app.py`) and FastAPI

---

# 🔍 Multi-Agent Modules & Capabilities

The repository organizes core graph implementations, sub-agents, and APIs into modular components.

## LangGraph Multi-Agent Core (`langgraph-multi-agent/` & `langgraph-implementation/`)

Includes:

- Stateful graph nodes, edges, and shared state definitions
- Supervisor / router logic for delegating tasks to specialist agents
- Multi-turn state persistence and collaborative agent synthesis

---

## Specialized Domain Sub-Agents & APIs

The orchestrator coordinates multiple domain-focused modules:

- **Crypto Market Intelligence:** `crypto_analysis_api/` for real-time cryptocurrency analysis
- **Sri Lankan Travel Concierge:** `ceylon_travel_agent.py` for custom itinerary planning
- **YouTube Video Intelligence:** `fastapi_youtube_video_analyzer.py` for transcript analysis
- **Conversational Chatbot API:** `Fast-api-chat-bot/` for general dialogue workflows

---

## Structured Outputs & Knowledge Grounding

Reliability across agent handoffs is enforced through:

- Schema-validated LLM responses (`llm_calling_with_structured_output.py`)
- Foundational agent utilities (`my_first_agent.py`)
- Reference policy documents (`hrdocument.pdf`, `leave_policy_overview.txt`) for retrieval testing

---

# 🏗 System Architecture

```text
User Request
 ↓
Gradio Multi-Agent Interface (gradio_app.py / main.py)
 ↓
LangGraph Orchestrator & Router (langgraph-multi-agent/multi_agent_system/)
 ├──► Crypto Analysis Agent (crypto_analysis_api/)
 ├──► Ceylon Travel Agent (ceylon_travel_agent.py)
 ├──► YouTube Video Analyzer (fastapi_youtube_video_analyzer.py)
 └──► FastAPI Chatbot Service (Fast-api-chat-bot/)
 ↓
Structured Output & State Aggregation (llm_calling_with_structured_output.py)
 ↓
Synthesized Multi-Agent Response
```

---

# 🖥 User Interface (Gradio)

The frontend interface was developed using:

## Gradio (`gradio_app.py`)

The UI allows users to interact with the multi-agent orchestrator directly from the browser without running CLI scripts manually.

Users can:

- Submit queries across travel, crypto, video analysis, or general topics
- Observe automated agent routing and synthesized responses
- Interact with multi-turn conversational sessions cleanly
- Test orchestrated workflows in real time

---

## Multi-Agent Routing & Collaboration Output

Add your multi-agent response output screenshot here:

```text
screenshots/agent_routing.png
```

![Multi-Agent Routing Output](screenshots/agent_routing.png)

---

# ✨ Key Features

## Intelligent Agent Delegation

- Automatically routes queries to the right specialist sub-agent
- Supports multi-domain workflows within a single orchestrated graph

## Modular Microservice & Agent Design

- Combines standalone Python agents with dedicated FastAPI sub-services
- Clean separation between graph state orchestration and UI presentation (`gradio_app.py`)

---

# 🛠 Technology Stack

## Programming

- Python

## Multi-Agent & LLM Orchestration

- LangGraph (`langgraph-implementation/`, `langgraph-multi-agent/`)
- LangChain
- Structured LLM Outputs (`llm_calling_with_structured_output.py`)

## Backend & Sub-Services

- FastAPI (`Fast-api-chat-bot/`, `crypto_analysis_api/`, `fastapi_youtube_video_analyzer.py`)
- Uvicorn

## Frontend

- Gradio (`gradio_app.py`)

## Development Tools

- Visual Studio Code / PyCharm (`.idea/`)
- Git

---

# 📂 Project Structure

```text
LangGraph-Multi-Agent/
│
├── langgraph-multi-agent/
│     └── multi_agent_system/
│           Core LangGraph multi-agent orchestrator & state graph definitions
│
├── langgraph-implementation/
│     LangGraph node, edge & conditional routing implementations
│
├── crypto_analysis_api/
│     FastAPI cryptocurrency market analysis sub-service
│
├── Fast-api-chat-bot/
│     FastAPI conversational chatbot sub-service
│
├── gradio_app.py
│     Interactive Gradio web interface for multi-agent interaction
│
├── main.py
│     Primary application & orchestrator entry point
│
├── ceylon_travel_agent.py
│     Sri Lankan travel planning specialist agent
│
├── fastapi_youtube_video_analyzer.py
│     YouTube transcript extraction & video intelligence agent
│
├── llm_calling_with_structured_output.py
│     Schema-enforced structured LLM response utilities
│
├── my_first_agent.py
│     Base agent setup & tool-calling patterns
│
├── hrdocument.pdf / leave_policy_overview.txt
│     Reference documents for retrieval & agent testing
│
├── requirements.txt
│     Project dependencies
│
├── .gitignore
│     Git ignore rules
│
└── README.md
```

---

# ⚙ Installation

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure environment variables

Set your LLM and external API keys in a `.env` file or system environment:

```env
OPENAI_API_KEY=your_api_key_here
```

---

# ▶ Run Application

## Option 1: Launch the Gradio Multi-Agent UI

```bash
python gradio_app.py
```

## Option 2: Run the Main Orchestrator

```bash
python main.py
```

The application will open in your browser.

---

# 🔄 System Workflow

```text
User Query (gradio_app.py)
        ↓
LangGraph State Initialization
        ↓
Supervisor / Router Node Evaluation
        ↓
Specialist Sub-Agent Execution
        ↓
State Aggregation & Structured Formatting
        ↓
Final Synthesized Response in Gradio UI
```

---

# 📊 System Evaluation

The multi-agent orchestrator is evaluated using:

## Routing Accuracy

Verifies that incoming queries are delegated to the correct specialist sub-agent.

---

## State & Output Consistency

Ensures shared graph state and structured LLM outputs remain valid across multi-step transitions.

---

## End-to-End Turnaround Latency

Measures execution time from Gradio prompt submission through sub-agent completion.

---

# 🌐 Repository Visibility

This is a **Public Repository**.

The source code, LangGraph multi-agent implementations, specialist sub-agents, FastAPI modules, and Gradio UI are open for portfolio review and demonstration.

---

# 🚀 Future Improvements

Future upgrades:

- Real-time execution graph visualizer showing active agent hops in Gradio
- Human-in-the-loop (HITL) approval checkpoints for high-impact agent actions
- Persistent checkpoint memory (SQLite / PostgreSQL) for long-running multi-agent threads
- Unified Docker Compose orchestration for all FastAPI sub-services and Gradio frontend
- Automated evaluation benchmarks for multi-agent routing accuracy

---

# 👨‍💻 Developed By

 LangGraph + Multi-Agent Orchestration + FastAPI + Gradio Application Built ❤️ by <a href="https://github.com/IleeshaUdari"><strong>M.G.Ileesha Udari Sasmitha</strong></a>
````[cite: 15]
