# 🤖 DroidFlow AI

<div align="center">

![DroidFlow AI Banner](docs/assets/banner.svg)

**Agentic AI Platform for Android Automation with n8n Orchestration**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![n8n Compatible](https://img.shields.io/badge/n8n-integrated-orange.svg)](https://n8n.io/)
[![GELab-Zero](https://img.shields.io/badge/GELab--Zero-powered-green.svg)](https://github.com/gelab-zero)
[![LangChain](https://img.shields.io/badge/LangChain-ready-purple.svg)](https://langchain.com/)

[Features](#-features) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Examples](#-examples)

</div>

---

## 🌟 What is DroidFlow AI?

**DroidFlow AI** is an intelligent automation platform that combines three powerful technologies:

| Component | Role | Description |
|-----------|------|-------------|
| 🤖 **GELab-Zero** | Vision Agent | Pre-trained 4B GUI agent that *sees* and *understands* Android screens |
| 🔄 **n8n** | Orchestration | Workflow automation engine for triggers, scheduling, and integrations |
| 🧠 **Agentic AI** | Intelligence | LLM-powered planning, reasoning, and multi-step task execution |

> **DroidFlow AI** enables you to build autonomous AI agents that can control Android devices, execute complex multi-step workflows, and integrate with hundreds of external services through n8n.

```
┌─────────────────────────────────────────────────────────────────┐
│                        DroidFlow AI                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│    ┌──────────┐     ┌──────────────┐     ┌──────────────┐       │
│    │   n8n    │────▶│  Agentic AI  │────▶│  GELab-Zero  │       │
│    │ Triggers │     │   Planner    │     │  GUI Agent   │       │
│    └──────────┘     └──────────────┘     └──────────────┘       │
│         │                  │                    │               │
│         │                  │                    ▼               │
│         │                  │           ┌──────────────┐         │
│         │                  │           │   Android    │         │
│         │                  │           │   Devices    │         │
│         │                  │           └──────────────┘         │
│         │                  │                    │               │
│         ▼                  ▼                    ▼               │
│    ┌─────────────────────────────────────────────────┐          │
│    │            Results, Screenshots, Data           │          │ 
│    └─────────────────────────────────────────────────┘          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### 🎯 Core Capabilities

| Feature | Description |
|---------|-------------|
| 👁️ **AI Vision** | GELab-Zero's pre-trained model understands UI elements visually |
| 🧠 **Agentic Planning** | LLM-powered agents break down tasks into executable steps |
| 🔄 **n8n Orchestration** | Schedule, trigger, and chain automations with 400+ integrations |
| 📱 **Multi-Device** | Control multiple Android devices simultaneously |
| 🔗 **Webhook Support** | Real-time callbacks for event-driven workflows |
| 🐳 **Docker Ready** | One-command deployment with Docker Compose |

### 🔧 What Can It Do?

```
✅ Open apps and navigate complex UIs autonomously
✅ Fill forms, search products, complete checkouts
✅ Respond to Slack/Discord messages by controlling Android apps
✅ Schedule daily automation tasks (social media, testing, monitoring)
✅ Chain Android actions with web APIs, databases, AI services
✅ Build intelligent mobile assistants and RPA bots
✅ Perform AI-driven app testing with natural language commands
```

---

## 🏗️ Architecture

### System Overview

```
                    ┌─────────────────────────────────────┐
                    │           External Triggers         │
                    │  (Webhooks, Schedules, APIs, Events)│
                    └───────────────┬─────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────┐
│                              n8n                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                │
│  │   Webhook   │  │  Schedule   │  │   Manual    │                │
│  │   Trigger   │  │   Trigger   │  │   Trigger   │                │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                │
│         └────────────────┼────────────────┘                       │
│                          ▼                                        │
│                 ┌─────────────────┐                               │
│                 │  HTTP Request   │──────────────────────────┐    │
│                 │  to DroidFlow   │                          │    │
│                 └─────────────────┘                          │    │
└──────────────────────────────────────────────────────────────│────┘
                                                               │
                    ┌──────────────────────────────────────────┘
                    │
                    ▼
┌───────────────────────────────────────────────────────────────────┐
│                       DroidFlow AI Server                         │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │                    Agentic AI Layer                        │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │   │
│  │  │   LangChain  │  │    CrewAI    │  │   Custom     │      │   │
│  │  │    Agents    │  │    Agents    │  │   Agents     │      │   │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │   │
│  │         └─────────────────┼─────────────────┘              │   │
│  │                           ▼                                │   │
│  │                  ┌─────────────────┐                       │   │
│  │                  │  Task Planner   │                       │   │
│  │                  │  (ReAct Loop)   │                       │   │
│  │                  └────────┬────────┘                       │   │
│  └───────────────────────────┼────────────────────────────────┘   │
│                              │                                    │
│  ┌───────────────────────────┼────────────────────────────────┐   │
│  │                   GELab-Zero Engine                        │   │
│  │                           ▼                                │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │   │
│  │  │  Screenshot  │  │  UI Vision   │  │    Action    │      │   │
│  │  │   Capture    │─▶│   Analysis   │─▶│   Executor   │      │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │   │
│  │                                              │             │   │
│  └──────────────────────────────────────────────┼─────────────┘   │
│                                                 │                 │
└─────────────────────────────────────────────────│─────────────────┘
                                                  │ ADB
                                                  ▼
                    ┌─────────────────────────────────────┐
                    │          Android Devices            │
                    │  ┌─────────┐  ┌─────────┐           │
                    │  │Emulator │  │Physical │  ...      │
                    │  │  5554   │  │ Device  │           │
                    │  └─────────┘  └─────────┘           │
                    └─────────────────────────────────────┘
```

### Agent Decision Flow

```
User Request: "Order a laptop from Amazon under $500"
                    │
                    ▼
        ┌───────────────────────┐
        │   LLM Task Planner    │
        │   (GPT-4/Claude/etc)  │
        └───────────┬───────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │    Generated Plan:    │
        │ 1. Open Amazon app    │
        │ 2. Search "laptop"    │
        │ 3. Apply price filter │
        │ 4. Select best match  │
        │ 5. Add to cart        │
        └───────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │   For each step:      │
        │                       │
        │   ┌───────────────┐   │
        │   │  GELab-Zero   │   │
        │   │ sees screen   │   │
        │   └───────┬───────┘   │
        │           │           │
        │   ┌───────▼───────┐   │
        │   │ Identifies    │   │
        │   │ UI elements   │   │
        │   └───────┬───────┘   │
        │           │           │
        │   ┌───────▼───────┐   │
        │   │ Executes      │   │
        │   │ tap/swipe/etc │   │
        │   └───────────────┘   │
        │                       │
        └───────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Android SDK (ADB)
- Android device/emulator with USB debugging enabled
- (Optional) n8n instance for workflow orchestration

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/droidflow-ai.git
cd droidflow-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify ADB connection
adb devices
```

### Start the Server

```bash
# Start DroidFlow AI API server
python -m src.api.server

# Server runs at http://localhost:8080
# API docs at http://localhost:8080/docs
```

### Your First Automation

```python
from droidflow import DroidFlowClient, Task

# Connect to DroidFlow AI
client = DroidFlowClient(host="localhost", port=8080)

# Connect to your Android device
device = await client.connect_device("emulator-5554")

# Execute an AI-powered task
result = await client.execute(Task(
    description="Open YouTube and search for 'Python tutorials'",
    device_id=device.id
))

print(f"Task completed: {result.success}")
print(f"Steps taken: {len(result.steps)}")
```

### Using with n8n

1. Import the workflow from `n8n-workflows/android-automation.json`
2. Configure the HTTP Request node to point to your DroidFlow AI server
3. Activate the workflow!

```json
// n8n HTTP Request body
{
  "task": "Open Instagram and like the first 3 posts in feed",
  "device_id": "emulator-5554"
}
```

---

## 📱 Supported Environments

### Android Devices

| Type | Support | Notes |
|------|---------|-------|
| Physical Devices | ✅ Full | USB debugging required |
| Android Studio AVD | ✅ Full | Best compatibility |
| Genymotion | ✅ Full | Best for production |
| Waydroid | ✅ Full | Best for Linux scaling |
| LDPlayer | ⚠️ Partial | Enable ADB mode |
| BlueStacks | ⚠️ Partial | Less reliable for AI vision |

### AI Backends

| Provider | Integration |
|----------|-------------|
| OpenAI (GPT-4) | ✅ LangChain tools |
| Anthropic (Claude) | ✅ LangChain tools |
| Local LLMs (Ollama) | ✅ LangChain tools |
| GELab-Zero Vision | ✅ Native |

---

## 🔌 n8n Integration

### Quick Setup

```
n8n Workflow:
[Schedule Trigger] → [HTTP Request to DroidFlow] → [Wait] → [Get Status] → [Process Results]
```

### Available Endpoints

| Endpoint | Method | Use Case |
|----------|--------|----------|
| `/api/v1/execute` | POST | Quick task execution |
| `/api/v1/tasks` | POST | Create task with options |
| `/api/v1/tasks/{id}` | GET | Poll task status |
| `/api/v1/devices` | GET | List available devices |

### Webhook Callbacks

DroidFlow AI can notify n8n when tasks complete:

```json
{
  "task": "Complete the checkout process",
  "webhook_url": "https://your-n8n.com/webhook/droidflow-callback"
}
```

### Sample Workflows Included

- `android-automation.json` - Basic scheduled automation
- `multi-agent-pipeline.json` - Advanced webhook-driven pipeline

---

## 🧠 Agentic AI Integration

### LangChain Example

```python
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor
from droidflow.langchain import create_droidflow_tools

# Create tools for your LangChain agent
tools = create_droidflow_tools(
    client=DroidFlowClient(),
    device_id="emulator-5554"
)

# Build your agent
agent = AgentExecutor(
    llm=ChatOpenAI(model="gpt-4"),
    tools=tools,
    verbose=True
)

# Run complex multi-step tasks
result = await agent.ainvoke({
    "input": "Check my email app for any unread messages and summarize them"
})
```

### Multi-Agent Workflow

```python
# Planner Agent → Executor Agent → Validator Agent

planner = PlannerAgent(llm=gpt4)
executor = DroidFlowExecutor(client=client)
validator = ValidationAgent(llm=gpt4)

plan = await planner.create_plan("Book a flight to NYC")
for step in plan.steps:
    result = await executor.execute(step)
    validation = await validator.check(result)
    if not validation.success:
        await planner.replan(step, validation.feedback)
```

---

## 📁 Project Structure

```
droidflow-ai/
├── 📄 README.md                    # This file
├── 📄 requirements.txt             # Python dependencies
├── 📄 docker-compose.yml           # Docker orchestration
├── 📄 config.yaml                  # Server configuration
│
├── 📁 src/
│   ├── 📁 gelab_client/            # GELab-Zero integration
│   │   ├── client.py               # Main client class
│   │   ├── device.py               # Device management
│   │   ├── tasks.py                # Task definitions
│   │   └── langchain.py            # LangChain tools
│   │
│   ├── 📁 api/                     # REST API server
│   │   ├── server.py               # FastAPI application
│   │   └── routes.py               # API endpoints
│   │
│   └── 📁 examples/                # Example scripts
│       ├── basic_automation.py     # Getting started
│       ├── multi_device.py         # Parallel execution
│       ├── n8n_webhook.py          # n8n integration
│       └── langchain_agent.py      # AI agent example
│
├── 📁 n8n-workflows/               # Ready-to-import workflows
├── 📁 docker/                      # Docker configuration
├── 📁 docs/                        # Documentation
└── 📁 tests/                       # Test suite
```

---

## 🎯 Use Cases

### 🛒 E-Commerce Automation
```python
Task(description="""
    1. Open Amazon app
    2. Search for 'wireless earbuds'
    3. Filter by 4+ stars, Prime eligible
    4. Add the cheapest option to cart
    5. Take a screenshot of the cart
""")
```

### 💬 Social Media Management
```python
Task(description="""
    1. Open Instagram
    2. Check Direct Messages
    3. Reply 'Thanks for reaching out!' to unread messages
    4. Like the latest 5 posts from @techcrunch
""")
```

### 🧪 Automated App Testing
```python
test_cases = [
    "Test login with valid credentials",
    "Test login with invalid password",
    "Test password reset flow",
    "Test logout functionality"
]

for test in test_cases:
    result = await client.execute(Task(description=test))
    assert result.success, f"Test failed: {test}"
```

### 🔄 Triggered Workflows (via n8n)
- **Slack message** → Open WhatsApp → Send reply
- **New email** → Check Android email app → Forward to team
- **Daily schedule** → Open fitness app → Log today's workout
- **Webhook** → Open banking app → Check balance → Send alert

---

## 🐳 Docker Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f droidflow

# Stop services
docker-compose down
```

### With Android Emulator

```yaml
# docker-compose.yml includes optional emulator service
services:
  droidflow:
    build: .
    ports:
      - "8080:8080"
    
  android-emulator:
    image: budtmo/docker-android:emulator_13.0
    ports:
      - "5554:5554"
      - "6080:6080"  # noVNC web interface
```

---

## 📊 API Reference

### Create Task

```bash
curl -X POST http://localhost:8080/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Open Settings and navigate to Wi-Fi",
    "device_id": "emulator-5554",
    "timeout": 120,
    "webhook_url": "https://your-callback.com/webhook"
  }'
```

### Quick Execute (n8n Compatible)

```bash
curl -X POST http://localhost:8080/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{"task": "Take a screenshot of the home screen"}'
```

### List Devices

```bash
curl http://localhost:8080/api/v1/devices
```

---

## 📚 Documentation

| Guide | Description |
|-------|-------------|
| [Getting Started](docs/getting-started.md) | Installation and first steps |
| [Emulator Setup](docs/emulator-setup.md) | Configure Android emulators |
| [n8n Integration](docs/n8n-integration.md) | Workflow orchestration |
| [Troubleshooting](docs/troubleshooting.md) | Common issues and fixes |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Vision Agent** | GELab-Zero (4B parameter GUI model) |
| **API Server** | FastAPI + Uvicorn |
| **Orchestration** | n8n |
| **AI Framework** | LangChain |
| **Device Control** | ADB (Android Debug Bridge) |
| **Containerization** | Docker + Docker Compose |
| **Testing** | Pytest + pytest-asyncio |

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

```bash
# Development setup
git clone https://github.com/yourusername/droidflow-ai.git
cd droidflow-ai
pip install -r requirements-dev.txt
pre-commit install

# Run tests
pytest tests/ -v
```

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **GELab-Zero** - The powerful GUI vision agent at the core
- **n8n** - Flexible workflow automation platform
- **LangChain** - AI agent framework
- **FastAPI** - Modern Python web framework
- The open-source Android automation community

---

<div align="center">

**Built with ❤️ for the AI automation community**

[⬆ Back to Top](#-droidflow-ai)

</div>
