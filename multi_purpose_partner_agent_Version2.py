#!/usr/bin/env python3
"""
Multi-purpose partner AI agent (minimal, runnable).
- Lightweight: only requires openai + Python stdlib
- Expects the model to return structured JSON actions:
  {"action":"final","answer":"..."} OR {"action":"create_ticket","args":{...}} etc.
- Mock tools: create_ticket, web_search, add_note (replace with real integrations later).
- Interactive loop: type questions and the agent responds or performs mock tool calls.
"""

import os
import json
import time
import re
import openai
from typing import Dict, Any, Optional

# ---------- CONFIG ----------
openai.api_key = os.environ.get("OPENAI_API_KEY")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")  # change if needed

# ---------- SIMPLE KB (keyword fallback) ----------
kb_docs = [
    {"id": "doc1", "title": "Cancel subscription", "text": "To cancel your subscription, go to Settings > Billing and click Cancel. Refunds depend on plan and purchase time."},
    {"id": "doc2", "title": "Reset password", "text": "Use 'Forgot password' on the sign-in screen; we'll email you a reset link."},
    {"id": "doc3", "title": "Refund policy", "text": "Refunds available within 14 days for annual plans; exceptions require support review."},
]

def search_kb_simple(query: str, k: int = 3):
    q = query.lower()
    hits = []
    for d in kb_docs:
        score = 0
        if q in d["title"].lower(): score += 3
        if q in d["text"].lower(): score += 1
        if score:
            hits.append((score, d))
    hits.sort(reverse=True, key=lambda x: x[0])
    return [h[1] for h in hits[:k]]

# ---------- MOCK TOOLS ----------
def tool_create_ticket(subject: str, body: str, priority: str = "normal") -> Dict[str, Any]:
    ticket_id = f"TICKET-{int(time.time())}"
    print(f"[MOCK TOOL] Created ticket {ticket_id}: {subject} (priority={priority})")
    return {"ticket_id": ticket_id, "status": "open", "subject": subject, "priority": priority}

def tool_web_search(query: str) -> Dict[str, Any]:
    # Replace with real search in production
    return {"results": [f"(mock) top result for '{query}'"], "query": query}

def tool_add_note(user_id: str, note: str) -> Dict[str, Any]:
    print(f"[MOCK TOOL] Note saved for {user_id}: {note}")
    return {"saved": True, "user_id": user_id}

TOOLS = {
    "create_ticket": tool_create_ticket,
    "web_search": tool_web_search,
    "add_note": tool_add_note,
}

# ---------- LLM CALL ----------
def llm_call(messages: list, max_tokens: int = 400) -> str:
    if not openai.api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in environment.")
    resp = openai.ChatCompletion.create(
        model=LLM_MODEL,
        messages=messages,
        temperature=0.0,
        max_tokens=max_tokens,
    )
    return resp["choices"][0]["message"]["content"]

# ---------- SYSTEM PROMPT ----------
SYSTEM_PROMPT = """
You are a helpful multi-purpose partner assistant. Use provided KB when helpful.
When you want to use a tool, respond ONLY with valid JSON exactly in one line, for example:
{"action":"create_ticket","args":{"subject":"...", "body":"...", "priority":"high"}}

Allowed tools: create_ticket, web_search, add_note

If you can directly answer, respond ONLY with:
{"action":"final","answer":"..."}
Always return valid JSON and nothing else.
"""

# ---------- ORCHESTRATOR ----------
def parse_json_from_text(text: str) -> Optional[Dict]:
    text = text.strip()
    # If the model returned only JSON, try direct parse
    try:
        return json.loads(text)
    except Exception:
        # Try to find a JSON object substring
        m = re.search(r"\{(?:.|\s)*\}", text)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None

def run_agent_once(user_id: str, user_message: str) -> Dict[str, Any]:
    kb_hits = search_kb_simple(user_message, k=3)
    kb_text = "\n".join([f"- {d['title']}: {d['text']}" for d in kb_hits]) or "(no KB hits)"

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"Relevant KB:\n{kb_text}"},
        {"role": "user", "content": user_message},
    ]

    raw = llm_call(messages)
    print("[LLM RAW]\n", raw)
    parsed = parse_json_from_text(raw)
    if not parsed:
        # If we cannot parse JSON, return raw answer
        return {"reply": raw, "tool_result": None}

    action = parsed.get("action")
    if action == "final":
        return {"reply": parsed.get("answer"), "tool_result": None}
    if action in TOOLS:
        args = parsed.get("args", {}) or {}
        if not isinstance(args, dict):
            return {"reply": "Tool args were malformed; expected an object.", "tool_result": None}
        try:
            result = TOOLS[action](**args)
        except TypeError as e:
            return {"reply": f"Tool call failed: {e}", "tool_result": None}
        # Give the tool result back to the model to finalize the reply
        messages.append({"role": "system", "content": f"TOOL_RESULT: {json.dumps(result)}"})
        raw2 = llm_call(messages)
        parsed2 = parse_json_from_text(raw2)
        if parsed2 and parsed2.get("action") == "final":
            return {"reply": parsed2.get("answer"), "tool_result": result}
        else:
            # fallback to raw text
            return {"reply": raw2, "tool_result": result}
    return {"reply": f"Unknown action: {action}", "tool_result": None}

# ---------- INTERACTIVE SHELL ----------
def interactive_shell():
    print("Multi-purpose partner agent (interactive). Type 'quit' to exit.")
    uid = "local_user"
    while True:
        try:
            q = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nexiting.")
            break
        if not q:
            continue
        if q.lower() in ("quit", "exit"):
            break
        try:
            out = run_agent_once(uid, q)
        except Exception as e:
            print("ERROR:", e)
            continue
        print("\nAgent:", out["reply"])
        if out.get("tool_result"):
            print("Tool result:", out["tool_result"])

if __name__ == "__main__":
    interactive_shell()