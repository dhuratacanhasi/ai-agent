# Gemini Personal Assistant Agent (CLI + Web)

Ky projekt implementon një **AI agent adaptiv** me **Google Gemini API**, i ndërtuar me arkitekturë të pastër dhe design patterns:

- **ReAct loop (Reason → Act → Observe)** për ekzekutim adaptiv
- **Strategy Pattern**: çdo tool është strategji e ndërrueshme
- **Factory/Registry Pattern**: `ToolRegistry` regjistron/ekzekuton tools dinamikisht
- **SRP/OCP/DIP**: `Agent`, `MemoryManager`, `ToolRegistry`, `BaseTool` të ndarë
- **Observer (opsional)**: `EventBus` për log/monitorim pa coupling

## Kërkesat
- Python **3.10+**
- Gemini API key në env: `GEMINI_API_KEY`

Windows (PowerShell):
```powershell
setx GEMINI_API_KEY "your_api_key"
```
Hape terminalin prapë pas `setx`.

## Instalimi
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Kjo përdor SDK-n e re **`google-genai`** (jo `google-generativeai` që është deprecated).

## Start (CLI)
```powershell
python cli.py
```

## Start (Web)
```powershell
python web_app.py
```
Pastaj hape: `http://127.0.0.1:5000`

## Tools të përfshira
- `calculator`: llogarit shprehje aritmetike bazike (safe eval)
- `time_now`: koha aktuale (timezone opsional)
- `weather`: moti (Open‑Meteo: geocoding + current weather)
- `read_file`: lexon një file lokal (me kufizime sigurie)
- `hn_top`: top stories nga Hacker News (API publike)

## Testim i shpejtë
- Pyet diçka që s’kërkon tool: “shpjego SOLID shkurt”
- Kërko kalkulim: “sa është (12*7)+5?”
- Kërko mot: “moti në Prishtinë sot”
- Lexo file: “lexo README.md”
- News: “ma jep top 5 Hacker News”

