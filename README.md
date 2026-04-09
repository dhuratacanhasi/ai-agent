# Personal Assistant AI Agent (CLI + Web)

This project implements an **adaptive AI agent** designed with clean software architecture (SOLID + GoF patterns).  
It supports **Gemini (google-genai)** and **OpenRouter (OpenAI-compatible)** backends.

## Architecture highlights
- **ReAct loop (Reason → Act → Observe)**: the agent decides when to call tools
- **Strategy Pattern**: each tool is an interchangeable strategy (implements `BaseTool`)
- **Factory/Registry Pattern**: `ToolRegistry` registers and executes tools dynamically (no `if/else` tool spaghetti)
- **SRP/OCP/DIP**: `Agent`, `MemoryManager`, `ToolRegistry`, `BaseTool`, and LLM clients are separated
- **Observer (optional/bonus)**: `EventBus` can log tool usage without coupling

## Requirements
- Python **3.10+**
- One of:
  - `GEMINI_API_KEY` (Gemini Developer API)
  - `OPENROUTER_API_KEY` (OpenRouter)

## Setup (Windows PowerShell)
Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### Option A: Gemini
```powershell
setx GEMINI_API_KEY "your_gemini_key"
```
Re-open the terminal after `setx`.

### Option B: OpenRouter
For the current terminal session:
```powershell
$env:OPENROUTER_API_KEY="sk-..."
$env:OPENROUTER_MODEL="openai/gpt-4o-mini"
```

## Run (CLI)
```powershell
python cli.py
```

Commands:
- `/exit` to quit
- `/clear` to reset in-session memory

## Run (Web)
```powershell
python web_app.py
```
Open in your browser: `http://127.0.0.1:5000`

## Included tools (5)
- `calculator`: safely evaluates basic arithmetic expressions
- `time_now`: returns current time (UTC or IANA timezone)
- `weather`: current weather via Open‑Meteo (no API key required)
- `read_file` (custom): reads local project files (restricted to the project directory)
- `hn_top` (custom): top stories from the Hacker News public API

## Quick tests
- Direct answer: `Explain SOLID briefly`
- Calculator: `What is (12*7)+5?`
- Weather: `What's the weather in Prishtina today?`
- File tool: `Read README.md`
- News: `Give me top 5 Hacker News stories`

