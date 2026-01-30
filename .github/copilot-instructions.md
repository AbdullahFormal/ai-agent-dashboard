# AI Agent Dashboard — Copilot Instructions

## Project Philosophy

This is a **controlled, observable AI agent system** — not an autonomous reasoning engine. Every design decision prioritizes determinism, safety boundaries, and execution visibility over intelligence or autonomy.

## Critical Constraints (Non-Negotiable)

- **Python only** — No JavaScript, no multi-language mixing
- **No orchestration frameworks** — LangGraph, AutoGen, CrewAI are forbidden
- **No autonomous planning** — Task decomposition is rule-based via `planner.py`
- **No shell access** — Tools execute Python functions only, no subprocess calls
- **No file writes outside `/data`** — Strict filesystem boundaries
- **Deterministic execution** — Same task + config = same execution trace
- **Maximum 5 commands to run** — From clone to running dashboard

## Architecture Overview

```
Task Input → Planner → Step Queue → Executor → Tool Registry
                ↓                        ↓
            Agent Controller ←────── Live Logging
                ↓
         Streamlit Dashboard (Observability Layer)
```

### Component Responsibilities

- **`planner.py`** — Converts task string to bounded step list (rule-based, NO LLM autonomy)
- **`executor.py`** — Executes whitelisted tools with timeout/retry enforcement
- **`agent.py`** — Step loop orchestration, state tracking, failure handling
- **`llm_wrapper.py`** — Abstraction layer (default: local stub, optional: API)
- **`dashboard.py`** — Streamlit UI for task input + live step streaming
- **`logger.py`** — Structured JSON logs (must be replayable)
- **`safety.py`** — Max steps, max tokens, timeout enforcement

## Key Patterns

### 1. Task Execution Flow

```python
# Always follow this sequence:
task = validate_task(input)  # Fail fast on invalid tasks
steps = planner.plan(task)   # Deterministic step generation
for step in steps:
    result = executor.execute(step["action"], step["input"])
    logger.log_step(step, result)
    if result.failed:
        handle_failure()  # Never hide failures
```

### 2. Tool Registration

All tools in `executor.py` must:
- Accept single `input_data` dict
- Return structured `{"success": bool, "output": any}` dict
- Enforce timeout via decorator
- Log entry/exit explicitly

Example:
```python
@tool_timeout(seconds=30)
def summarize_text(input_data: dict) -> dict:
    logger.log_tool_start("summarize_text")
    # Implementation
    return {"success": True, "output": summary}
```

### 3. Failure Handling (Mandatory)

Every failure case must produce:
1. Structured log entry
2. Clean error state (no exceptions bubbling up)
3. User-visible error in dashboard

Test these scenarios:
- Invalid task format
- Tool execution timeout
- Max steps exceeded
- Tool returning failure state

### 4. Configuration-Driven Behavior

**All tunables in `configs/agent_config.yaml`:**
```yaml
max_steps: 10
step_timeout_seconds: 30
max_retries: 2
llm_mode: "stub"  # or "api"
log_level: "INFO"
```

Never hardcode limits — always reference config.

### 5. LLM Abstraction

`llm_wrapper.py` must be swappable without touching agent logic:
```python
# Default stub mode (no API calls)
llm = LLMWrapper(mode="stub")
response = llm.generate(prompt)  # Returns mock deterministic response

# Optional API mode (clearly marked)
llm = LLMWrapper(mode="api", provider="openai")
response = llm.generate(prompt)  # Real API call
```

## Development Workflows

### Initial Setup
```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python src/main.py
```

### Running Tests
```bash
pytest tests/ -v
pytest tests/test_agent.py::test_invalid_task  # Specific failure case
```

### Local Dashboard
```bash
python src/main.py  # Opens Streamlit on localhost:8501
```

### Log Inspection
All logs in JSON format at `logs/agent_execution.json`:
```json
{"timestamp": "...", "step_id": 1, "action": "summarize_text", "status": "success"}
```

## Common Gotchas

1. **Don't add async/await** — Keep execution synchronous for determinism
2. **No dynamic tool loading** — All tools registered at startup in `executor.py`
3. **No recursion** — Agent cannot call itself or modify its own plan
4. **Streamlit state management** — Use `st.session_state` for step logs, not globals
5. **Config changes require restart** — No hot-reloading of `agent_config.yaml`

## Testing Requirements

Every PR must include tests for:
- Valid task execution (happy path)
- At least 2 failure modes (invalid input, timeout, etc.)
- Tool registry isolation (one tool failure ≠ system crash)

Example test structure:
```python
def test_task_execution_timeout():
    task = "Long-running task"
    config = {"step_timeout_seconds": 1}
    agent = Agent(config)
    result = agent.execute(task)
    assert result.status == "timeout"
    assert "exceeded timeout" in result.error_message
```

## File Boundaries

- **Core logic** → `src/core/` (planner, agent, executor)
- **External integrations** → `src/models/` (LLM wrapper only)
- **UI layer** → `src/api/` (Streamlit dashboard)
- **Cross-cutting** → `src/utils/` (logging, safety, validation)
- **Sample data** → `data/sample_tasks.json`
- **Never write to** → Root directory, `src/`, or `configs/` at runtime

## Dashboard Constraints

- **Single-user only** — No auth, no multi-session support
- **No persistence** — Logs clear on app restart
- **Live streaming** — Use `st.empty()` + loop for step updates
- **No fancy UI** — Focus on functionality: input box, log stream, result panel

## README Documentation Standard

When updating README.md, always include:
1. **Capabilities** — Specific example tasks (e.g., "Summarize text + extract entities")
2. **Non-capabilities** — What it explicitly cannot do (e.g., "No web scraping, no file operations")
3. **Safety boundaries** — Max steps, timeouts, filesystem restrictions
4. **Failure modes** — How to trigger and observe each failure case
5. **Known limitations** — Be honest about constraints (e.g., "No parallel execution")

## Client/Resume Signal

This project demonstrates:
- Agent systems ≠ autonomous black boxes
- Execution control through configuration
- Observability as a first-class concern
- Safe integration of AI into production systems

When explaining this project, emphasize:
> "A controlled agent execution framework with full visibility into decision-making, explicit failure handling, and deterministic behavior — suitable for production integration."

## Disqualifiers (Never Implement)

- ❌ Self-modifying agents
- ❌ Autonomous tool discovery
- ❌ Recursive reasoning loops
- ❌ Hidden LLM calls without logging
- ❌ External API calls without timeout
- ❌ Dynamic code execution (eval, exec)
- ❌ Overengineered abstractions (factories, builders, strategy patterns for simple cases)

---

**Last Updated:** 2026-01-30  
**Spec Version:** v1.0 (Locked Delivery-Grade Roadmap)
