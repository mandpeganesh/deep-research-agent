# 🔬 Deep Research Agent

An AI-powered deep research assistant that takes a topic, asks clarifying questions to understand your needs, autonomously searches the web, synthesizes findings into a detailed report, and emails it to you — all orchestrated by a multi-agent pipeline built with the [OpenAI Agents SDK](https://github.com/openai/openai-agents-python).

---

## ✨ Features

- **Clarifying questions** — Before searching, the agent asks 3 targeted questions to understand your scope, angle, and intent
- **Intelligent search planning** — A planner agent designs focused search queries tailored to your answers
- **Parallel web search** — Multiple searches run concurrently via DuckDuckGo for speed
- **Detailed report generation** — A writer agent synthesizes all findings into a 1000+ word markdown report
- **Automated email delivery** — The finished report is sent to your inbox as a formatted HTML email via SendGrid
- **Agents-as-tools + handoffs** — The manager agent orchestrates specialist agents as tools, then hands off to the email agent at the end
- **Gradio UI** — Clean two-step web interface for entering queries and answers

---

## 🏗️ Architecture

```
User Query
    │
    ▼
ClarificationAgent          ← Generates 3 clarifying questions
    │
    ▼ (user answers)
ManagerAgent (GPT-4o)       ← Orchestrator
    ├── plan_searches()     ← PlannerAgent as tool
    ├── search_web() ×5     ← SearchAgent as tool (parallel)
    ├── write_report()      ← WriterAgent as tool
    └── handoff ──────────► EmailAgent  ← Sends HTML email
```

| Agent | Model | Role |
|---|---|---|
| `ClarificationAgent` | gpt-4o-mini | Generates 3 scoping questions |
| `PlannerAgent` | gpt-4o-mini | Designs 5 targeted search queries |
| `SearchAgent` | gpt-4o-mini | Searches DuckDuckGo, summarizes results |
| `WriterAgent` | gpt-4o-mini | Writes the full markdown report |
| `EmailAgent` | gpt-4o-mini | Converts report to HTML and sends email |
| `ManagerAgent` | gpt-4o | Orchestrates the entire pipeline |

---

## 📁 Project Structure

```
DeepResearchAgent/
├── deep_research.py          # Gradio UI + entry point
├── research_manager.py       # ManagerAgent + ResearchManager runner
├── clarification_agent.py    # Generates clarifying questions
├── planner_agent.py          # Plans web searches
├── search_agent.py           # Executes DuckDuckGo searches
├── writer_agent.py           # Writes the final report
├── email_agent.py            # Sends the report via SendGrid
├── pyproject.toml            # Dependencies (uv)
├── .env                      # API keys (not committed)
└── README.md
```

---

## ⚙️ Setup

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- OpenAI API key
- SendGrid API key + a verified sender email

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/deep-research-agent.git
cd deep-research-agent
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-...
SENDGRID_API_KEY=SG...
```

### 4. Update email addresses

In `email_agent.py`, replace the placeholder addresses with your own:

```python
from_email = Email("you@yourdomain.com")   # Must be a verified SendGrid sender
to_email   = To("recipient@example.com")
```

### 5. Run the app

```bash
uv run deep_research.py
```

Then open [http://127.0.0.1:7860](http://127.0.0.1:7860) in your browser.

---

## 🚀 Usage

1. Type your research topic in the text box and click **Get Clarifying Questions**
2. Answer the 3 questions to help the agent focus its research
3. Click **🚀 Run Research**
4. Watch the status stream as the agent plans, searches, and writes
5. Read the full report in the UI — and check your inbox for the HTML email

---

## 🔑 Environment Variables

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `SENDGRID_API_KEY` | Your SendGrid API key for email delivery |

---

## 🛠️ Tech Stack

- [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) — agent orchestration, tools, handoffs
- [Gradio](https://www.gradio.app/) — web UI
- [LangChain Community](https://github.com/langchain-ai/langchain) — DuckDuckGo search wrapper
- [SendGrid](https://sendgrid.com/) — transactional email
- [Pydantic](https://docs.pydantic.dev/) — structured agent outputs
- [uv](https://docs.astral.sh/uv/) — fast Python package manager

---

## 📄 License

MIT