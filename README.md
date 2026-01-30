# AI Agent Dashboard

A **controlled, observable AI agent execution system** designed for safe integration into production environments. This project demonstrates execution control, observability, and deterministic behavior — not autonomous black-box reasoning.

---

## 📚 Documentation

- **[GUIDE.md](GUIDE.md)** - Simple guide for non-technical users and everyday usage
- **[EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md)** - Business case, ROI analysis, and client-facing overview
- **README.md** (this file) - Technical documentation for developers

---

## 🎯 Project Philosophy

This is an agent system built for **control and visibility**, not autonomy. Every design decision prioritizes:
- **Deterministic execution** — Same task + config = same trace
- **Safety boundaries** — Explicit limits on steps, timeouts, file access
- **Execution visibility** — Full JSON logs, live dashboard streaming
- **Failure handling** — Every failure mode is observable and recoverable

## ✅ What This Agent Can Do

- **Summarize text** using rule-based extraction
- **Extract entities** from input text (keywords, topics)
- **Classify sentiment** (positive/negative/neutral)
- **Multi-step workflows** (e.g., "summarize and extract entities")
- Execute tasks with **configurable safety limits**
- Provide **real-time execution logs** via Streamlit dashboard

## ❌ What This Agent Cannot Do

- No web scraping or HTTP requests
- No file operations outside `/data` and `/logs`
- No shell command execution
- No autonomous planning or self-modification
- No recursive reasoning loops
- No external API calls without explicit configuration

## 🏗️ Architecture

```
Task Input → Planner → Step Queue → Executor → Tool Registry
                ↓                        ↓
            Agent Controller ←────── Live Logging
                ↓
         Streamlit Dashboard (Observability Layer)
```

### Core Components

- **`planner.py`** — Rule-based task decomposition (deterministic, no LLM autonomy)
- **`executor.py`** — Whitelisted tool registry with timeout enforcement
- **`agent.py`** — Step orchestration, retry logic, state tracking
- **`llm_wrapper.py`** — Abstraction layer (default: stub mode, optional: API)
- **`logger.py`** — Structured JSON logging (replayable execution traces)
- **`safety.py`** — Max steps, timeout, filesystem boundary enforcement
- **`dashboard.py`** — Streamlit UI for live execution visibility

## 🚀 Quick Start (≤ 5 Commands)

### Windows
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

### Linux/Mac
```bash
chmod +x run.sh
./run.sh
```

The dashboard opens at `http://localhost:8501`

## 📋 Example Tasks

Try these in the dashboard:

```
Summarize the following text and extract key entities
Classify sentiment and extract main topics
Summarize text: Your text here
```

## 🔒 Safety Boundaries

All limits configured in `configs/agent_config.yaml`:

- **Max Steps**: 10 (prevents runaway execution)
- **Step Timeout**: 30 seconds per tool
- **Max Retries**: 2 per failed step
- **File Writes**: Only `/data` and `/logs` directories
- **No Shell Access**: Tools execute Python functions only

## 📊 Execution Visibility

Every execution produces structured JSON logs:

```json
{
  "timestamp": "2026-01-30T10:30:00Z",
  "event": "step_complete",
  "step_id": 1,
  "action": "summarize_text",
  "success": true,
  "output": "..."
}
```

Logs are stored in `logs/agent_execution.json` and streamed live to the dashboard.

## 🧪 Testing

Run the test suite:

```bash
pytest tests/ -v
```

### Test Coverage

- ✅ Valid task execution (happy path)
- ✅ Invalid task rejection
- ✅ Timeout handling
- ✅ Max steps exceeded
- ✅ Tool failure and retry logic
- ✅ Full integration pipeline

## ⚙️ Configuration

Edit `configs/agent_config.yaml` to tune behavior:

```yaml
max_steps: 10                    # Maximum steps per task
step_timeout_seconds: 30         # Timeout per tool execution
max_retries: 2                   # Retries for failed steps
llm_mode: "stub"                 # "stub" (default) or "api"
log_level: "INFO"                # DEBUG, INFO, WARNING, ERROR
abort_on_tool_failure: false     # Continue or abort on failure
```

## 🛠️ Failure Modes (Demonstrable)

This system explicitly handles these failure scenarios:

1. **Invalid Task Format**
   ```
   Task: "Invalid task with no patterns"
   Result: Fails during planning with error message
   ```

2. **Tool Execution Timeout**
   ```
   Config: step_timeout_seconds = 1
   Result: Tool aborted, retry triggered or failure logged
   ```

3. **Max Steps Exceeded**
   ```
   Task: "Summarize and extract" (2 steps)
   Config: max_steps = 1
   Result: Planning fails with step limit error
   ```

4. **Tool Failure**
   ```
   Nonexistent tool requested
   Result: Logged as failure, execution continues (unless abort_on_tool_failure=true)
   ```

## 📁 Project Structure

```
ai_agent_dashboard/
├── src/
│   ├── core/              # Planner, executor, agent
│   ├── models/            # LLM wrapper
│   ├── api/               # Streamlit dashboard
│   ├── utils/             # Logger, safety enforcer
│   └── main.py            # Entry point
├── configs/
│   └── agent_config.yaml  # All tunables
├── data/                  # Sample tasks
├── tests/                 # Pytest suite
├── logs/                  # Execution logs (auto-created)
├── requirements.txt
└── README.md
```

## 🔧 Development Workflow

### Add a New Tool

1. Implement in `src/core/executor.py`:
   ```python
   def _your_tool(self, input_data: Any) -> Dict[str, Any]:
       # Implementation
       return {'result': 'output'}
   ```

2. Register in `_register_tools()`:
   ```python
   'your_tool': self._your_tool
   ```

3. Add pattern in `src/core/planner.py`:
   ```python
   r'your pattern': ['your_tool']
   ```

### Enable API Mode

1. Install provider package:
   ```bash
   pip install openai
   ```

2. Update `configs/agent_config.yaml`:
   ```yaml
   llm_mode: "api"
   llm_provider: "openai"
   ```

3. Set environment variable:
   ```bash
   export OPENAI_API_KEY="your-key"
   ```

## ⚡ Known Limitations

- **Single-user dashboard** — No multi-session support
- **Synchronous execution** — No parallel tool execution
- **No hot-reload** — Config changes require restart
- **Rule-based planning** — No LLM-driven task decomposition
- **Limited tool set** — Stub implementations for demonstration

## 🎓 What This Demonstrates

For **technical interviews and client projects**:

- ✅ Agent systems can be **deterministic and controlled**
- ✅ Execution visibility through **structured logging**
- ✅ Safety through **explicit boundaries** (not prompts)
- ✅ Production-ready patterns for **agent integration**

## 📝 License

MIT License — Free to use and modify

---

**Built to demonstrate**: Control, observability, and safe integration of AI agents into real systems.

**Not built for**: Autonomous reasoning, research experiments, or black-box intelligence.
