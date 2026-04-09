from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict

from flask import Flask, jsonify, request

from bootstrap import build_agent


app = Flask(__name__)


@dataclass
class SessionState:
    agent_id: str


# Minimal in-memory single-session agent.
# (Good enough for an assignment demo; CLI remains the primary required interface.)
AGENT = build_agent()


@app.get("/")
def index():
    return """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Gemini Agent</title>
  <style>
    body { font-family: system-ui, Arial; margin: 0; background: #0b1020; color: #e8ecff; }
    .wrap { max-width: 900px; margin: 0 auto; padding: 24px; }
    .card { background: #111a33; border: 1px solid #23305b; border-radius: 14px; padding: 16px; }
    .row { display: flex; gap: 12px; margin-top: 12px; }
    input { flex: 1; padding: 12px 14px; border-radius: 12px; border: 1px solid #2a3b77; background: #0b1020; color: #e8ecff; }
    button { padding: 12px 14px; border-radius: 12px; border: 1px solid #2a3b77; background: #1a2a66; color: #e8ecff; cursor: pointer; }
    pre { white-space: pre-wrap; word-break: break-word; }
    .msg { padding: 10px 12px; border-radius: 12px; margin: 10px 0; border: 1px solid #23305b; }
    .me { background: #0b1020; }
    .agent { background: #121f44; }
  </style>
</head>
<body>
  <div class="wrap">
    <h2>Gemini Personal Assistant Agent</h2>
    <div class="card">
      <div id="chat"></div>
      <div class="row">
        <input id="q" placeholder="Write a message..." />
        <button onclick="send()">Send</button>
        <button onclick="clearMem()">Clear</button>
      </div>
    </div>
  </div>
<script>
  const chat = document.getElementById('chat');
  const q = document.getElementById('q');
  q.addEventListener('keydown', (e) => { if (e.key === 'Enter') send(); });

  function addMsg(text, who) {
    const d = document.createElement('div');
    d.className = 'msg ' + who;
    d.innerHTML = '<pre>' + text.replaceAll('<','&lt;') + '</pre>';
    chat.appendChild(d);
    window.scrollTo(0, document.body.scrollHeight);
  }

  async function send() {
    const text = q.value.trim();
    if (!text) return;
    q.value = '';
    addMsg('You: ' + text, 'me');
    const res = await fetch('/api/chat', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({message: text})});
    const data = await res.json();
    addMsg('Agent: ' + (data.answer || data.error || 'No answer'), 'agent');
  }

  async function clearMem() {
    await fetch('/api/clear', { method: 'POST' });
    chat.innerHTML = '';
  }
</script>
</body>
</html>
"""


@app.post("/api/chat")
def api_chat():
    if not os.getenv("GEMINI_API_KEY") and not os.getenv("OPENROUTER_API_KEY"):
        return jsonify({"error": "Missing GEMINI_API_KEY or OPENROUTER_API_KEY."}), 400
    payload: Dict = request.get_json(force=True) or {}
    msg = str(payload.get("message", "")).strip()
    if not msg:
        return jsonify({"error": "Missing message."}), 400
    try:
        answer = AGENT.run_turn(msg)
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.post("/api/clear")
def api_clear():
    global AGENT
    AGENT = build_agent()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

