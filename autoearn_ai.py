"""AutoEarn AI foundation: local-first freelance CRM and AI drafting API.

External actions (sending messages, submitting bids, publishing, delivery and marking
payments received) are deliberately approval-gated. AI drafts are not sent automatically.
"""
from __future__ import annotations

import json
import os
import sqlite3
import urllib.request
import urllib.error
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

APP_DIR = Path(os.getenv("AUTOEARN_DATA_DIR", Path.home() / ".autoearn"))
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "autoearn_ai.db"
app = FastAPI(title="AutoEarn AI", version="0.1.0",
              description="AI-assisted freelance operations with approval gates.")
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
                   allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS leads(
          id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, business TEXT NOT NULL,
          contact TEXT DEFAULT '', source_url TEXT DEFAULT '', service TEXT DEFAULT '',
          notes TEXT DEFAULT '', status TEXT NOT NULL DEFAULT 'new', score INTEGER DEFAULT 0)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS tasks(
          id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, lead_id INTEGER,
          kind TEXT NOT NULL, input TEXT NOT NULL, output TEXT DEFAULT '',
          status TEXT NOT NULL DEFAULT 'draft', approved_at TEXT DEFAULT '',
          FOREIGN KEY(lead_id) REFERENCES leads(id))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS payments(
          id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, client TEXT NOT NULL,
          amount REAL NOT NULL, currency TEXT NOT NULL, verified INTEGER NOT NULL DEFAULT 0,
          reference TEXT DEFAULT '')""")
        conn.commit()
        yield conn
    finally:
        conn.close()

class LeadIn(BaseModel):
    business: str = Field(min_length=1, max_length=180)
    contact: str = Field(default="", max_length=180)
    source_url: str = Field(default="", max_length=1000)
    service: str = Field(default="", max_length=300)
    notes: str = Field(default="", max_length=4000)

class AgentRunIn(BaseModel):
    lead_id: int | None = None
    kind: str = Field(pattern="^(qualify_lead|write_pitch|create_sample|client_reply|review_work)$")
    brief: str = Field(default="", max_length=12000)

class PaymentIn(BaseModel):
    client: str = Field(min_length=1, max_length=180)
    amount: float = Field(gt=0)
    currency: str = Field(pattern="^(BDT|USD)$")
    reference: str = Field(default="", max_length=500)
    verified: bool = False

def ask_ai(system: str, user: str) -> str:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise HTTPException(503, "AI is not connected yet. Add OPENAI_API_KEY to the server environment; never paste it into chat or commit it.")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    body = json.dumps({"model": model, "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": user}
    ], "temperature": 0.3}).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            data = json.loads(response.read().decode())
        return data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise HTTPException(502, "AI provider rejected the API key or account permissions.")
        raise HTTPException(502, f"AI provider request failed ({e.code}).")
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
        raise HTTPException(502, "Could not complete the AI request. Check the connection and provider settings.")

ROLES = {
 "qualify_lead": ("You are AutoEarn's cautious lead analyst for a Bangladesh-based beginner freelancer. "
   "Score only evidence supplied; identify missing facts, scam signals, fit, and a next step. Never invent facts. "
   "Return a concise score from 0-10, evidence, risks, and recommendation."),
 "write_pitch": ("You are AutoEarn's ethical sales agent. Write a concise, specific, truthful proposal based only "
   "on supplied facts. Do not claim experience, results, credentials, or availability that were not provided. "
   "Respect platform rules and do not request off-platform contact."),
 "create_sample": ("You are AutoEarn's work creator. Produce a clearly labelled SAMPLE based on the brief. "
   "Do not use real client confidential data or invent factual claims. State assumptions and items to confirm."),
 "client_reply": ("You are AutoEarn's client manager. Draft a polite, simple-English or natural-Bangla reply. "
   "Do not promise a deadline, price, refund, or scope not authorized in the brief."),
 "review_work": ("You are AutoEarn's strict quality reviewer. Check brief compliance, unsupported facts, grammar, "
   "privacy, scope, platform rules and missing confirmations. Return PASS or FIX and exact reasons. Do not "
   "silently invent missing facts.")
}

@app.get("/")
def dashboard_page():
    return FileResponse(Path(__file__).with_name("dashboard.html"))

@app.get("/health")
def health():
    return {"ok": True, "app": "AutoEarn AI", "version": app.version,
            "ai_configured": bool(os.getenv("OPENAI_API_KEY"))}

@app.get("/dashboard")
def dashboard():
    with db() as c:
        leads = c.execute("SELECT COUNT(*) n FROM leads").fetchone()["n"]
        tasks = c.execute("SELECT COUNT(*) n FROM tasks").fetchone()["n"]
        drafts = c.execute("SELECT COUNT(*) n FROM tasks WHERE status='draft'").fetchone()["n"]
        verified = c.execute("SELECT COALESCE(SUM(amount),0) n FROM payments WHERE verified=1 AND currency='BDT'").fetchone()["n"]
        pending = c.execute("SELECT COALESCE(SUM(amount),0) n FROM payments WHERE verified=0 AND currency='BDT'").fetchone()["n"]
        recent = [dict(x) for x in c.execute("SELECT id,created_at,business,service,status,score FROM leads ORDER BY id DESC LIMIT 10")]
    return {"monthly_target_bdt": 50000, "leads": leads, "ai_tasks": tasks,
            "drafts_awaiting_approval": drafts, "verified_income_bdt": verified,
            "unverified_income_bdt": pending, "recent_leads": recent}

@app.post("/leads")
def add_lead(item: LeadIn):
    with db() as c:
        cur = c.execute("INSERT INTO leads(created_at,business,contact,source_url,service,notes) VALUES(?,?,?,?,?,?)",
            (now(), item.business, item.contact, item.source_url, item.service, item.notes))
        c.commit()
        return {"id": cur.lastrowid, "status": "new"}

@app.get("/leads")
def list_leads():
    with db() as c:
        return [dict(x) for x in c.execute("SELECT * FROM leads ORDER BY id DESC LIMIT 200")]

@app.post("/agents/run")
def run_agent(item: AgentRunIn):
    with db() as c:
        lead = None
        if item.lead_id is not None:
            row = c.execute("SELECT * FROM leads WHERE id=?", (item.lead_id,)).fetchone()
            if row is None:
                raise HTTPException(404, "Lead not found")
            lead = dict(row)
        context = json.dumps({"lead": lead, "brief": item.brief}, ensure_ascii=False)
        output = ask_ai(ROLES[item.kind], context)
        cur = c.execute("INSERT INTO tasks(created_at,lead_id,kind,input,output,status) VALUES(?,?,?,?,?,'draft')",
            (now(), item.lead_id, item.kind, context, output))
        if item.kind == "qualify_lead" and lead:
            import re
            m = re.search(r"(?i)score\s*[:=]?\s*(\d{1,2})", output)
            if m:
                c.execute("UPDATE leads SET score=? WHERE id=?", (min(10, int(m.group(1))), item.lead_id))
        c.commit()
        return {"task_id": cur.lastrowid, "kind": item.kind, "status": "draft",
                "output": output, "external_action_taken": False}

@app.get("/tasks")
def list_tasks():
    with db() as c:
        return [dict(x) for x in c.execute("SELECT * FROM tasks ORDER BY id DESC LIMIT 100")]

@app.post("/tasks/{task_id}/approve")
def approve_task(task_id: int):
    with db() as c:
        row = c.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Task not found")
        c.execute("UPDATE tasks SET status='approved', approved_at=? WHERE id=?", (now(), task_id))
        c.commit()
        return {"task_id": task_id, "status": "approved",
                "notice": "Approval records your review only; this foundation does not send, submit, publish, or deliver externally."}

@app.post("/payments")
def add_payment(item: PaymentIn):
    # Payment verification is intentionally not inferred from screenshots or AI.
    with db() as c:
        cur = c.execute("INSERT INTO payments(created_at,client,amount,currency,verified,reference) VALUES(?,?,?,?,?,?)",
            (now(), item.client, item.amount, item.currency, int(item.verified), item.reference))
        c.commit()
        return {"payment_id": cur.lastrowid, "verified": item.verified,
                "warning": "Only mark verified after checking the actual receiving account."}

@app.get("/payments")
def list_payments():
    with db() as c:
        return [dict(x) for x in c.execute("SELECT * FROM payments ORDER BY id DESC LIMIT 100")]
