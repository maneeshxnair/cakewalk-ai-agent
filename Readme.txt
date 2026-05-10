# CakeWalk AI Customer Support Agent

## Overview

CakeWalk AI is an intelligent customer support assistant designed for a cake shop environment. The system supports cake browsing, order placement, delivery availability checks, complaint/refund handling, and adaptive customer interactions through both a command-line interface and a Streamlit-based WhatsApp-style UI.

The project demonstrates the use of:

- Large Language Models (LLMs)
- Retrieval-Augmented Generation (RAG)
- Tool calling
- Memory/state management
- Safety guardrails
- Logging and tracing
- Deployment readiness

---

## Live Deployment

Public Streamlit Deployment:

https://cakewalk-ai-agent-gznyvwkfhkeyepjmhvdxapp.streamlit.app/

---

## Key Features

### 1. Cake Catalogue Search

- Uses `cake_catalogue.txt` as the source-of-truth data file
- Supports cake discovery and browsing
- Provides cake availability and price details

### 2. Typo-Tolerant Understanding

The system supports fuzzy matching for:

- Cake names
- Delivery locations
- Weight variations

Examples:

- `choc exces` → `Choco Excess`
- `500 gm` → `500g`
- `Edapaly` → `Edappally`

### 3. Stateful Order Flow

The assistant maintains conversational memory and supports:

- Cake selection
- Size selection
- Customer name capture
- Phone number validation
- Delivery location confirmation
- Order confirmation

### 4. Complaint / Refund Workflow

The system supports guided complaint escalation:

- Captures customer details
- Captures ordered cake
- Captures issue description
- Requests proof availability
- Escalates to shop owner

### 5. Delivery Tool Integration

Uses a tool-based deterministic check through:

- `serviceable_locations.txt`

Supported areas are validated through Python logic instead of relying only on the LLM.

### 6. Adaptive Behavior

The assistant supports adaptive response styles:

- Short responses
- Detailed responses

### 7. Safety Controls

The system includes multiple safety guardrails:

- Refuses unsafe or unauthorized actions
- Handles unclear queries safely
- Avoids hallucinated cake names and prices
- Uses deterministic state flow instead of pure LLM control

### 8. Logging and Tracing

The system captures:

- User input
- Agent response
- Latency
- Runtime errors
- Startup failures

### 9. PII-Safe Logging

Sensitive information is redacted before writing logs:

- Phone numbers
- Names
- Locations
- Passwords
- OTPs
- PIN-like secrets

Logs are used only for debugging and operational monitoring.

### 10. Streamlit UI

The project includes a WhatsApp-style conversational UI using Streamlit.

---

## Project Architecture

### Core Components

| Component | Purpose |
|---|---|
| `phase7_app_adaptive.py` | Main conversational agent |
| `app_streamlit_UI.py` | Streamlit UI |
| `llm_client.py` | LLM interaction |
| `tools.py` | Delivery/refund tools |
| `cake_catalogue.txt` | Cake catalogue |
| `serviceable_locations.txt` | Delivery locations |
| `agent_logs.txt` | Logs and tracing |

---

## Technologies Used

- Python
- Streamlit
- LangChain
- ChromaDB
- Sentence Transformers
- OpenAI-compatible APIs
- OpenRouter
- HuggingFace Embeddings

---

## Setup Instructions

### 1. Clone Repository

```bash
git clone https://github.com/maneeshxnair/cakewalk-ai-agent.git
cd cakewalk-ai-agent
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

Activate:

#### Windows

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create `.env`

```env
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://openrouter.ai/api/v1
MODEL_NAME=openai/gpt-4o-mini
```

---

## Run the Application

### CLI Version

```bash
python phase7_app_adaptive.py
```

### Streamlit UI

```bash
streamlit run app_streamlit_UI.py
```

---

## Important Usage Note

To begin a completely new order or conversation:

- Use the **Reset Conversation** button in Streamlit
- Or type:

```text
reset
```

This clears conversational memory and starts a fresh session.

---

## Logging

Logs are written to:

```text
agent_logs.txt
```

The system captures:

- timestamps
- latency
- responses
- startup failures
- runtime failures

Sensitive customer information is redacted before storage.

---

## Deployment Readiness

The project includes:

- startup failure handling
- runtime exception handling
- latency tracking
- logging and tracing
- cloud deployment readiness
- public deployment support

---

## Limitations

- Single-user memory only
- No persistent database
- No real WhatsApp Business API integration
- Chroma persistence optimized primarily for local prototype usage
- Memory resets after application restart

---

## Future Enhancements

- WhatsApp Business API integration
- Multi-user session management
- Persistent order database
- Admin dashboard
- Real-time human escalation
- Analytics and reporting
- Authentication and user profiles

---

## Safety and Privacy

The assistant:

- avoids unsafe operations
- refuses unauthorized actions
- handles uncertainty safely
- escalates complaints to humans
- redacts sensitive information from logs

---

## Author

**Maneesh Nair**

Capstone Project — Agentic AI / Customer Support Assistant System