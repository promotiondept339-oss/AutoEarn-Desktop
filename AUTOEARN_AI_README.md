# AutoEarn AI (foundation)

Unified foundation for the AutoEarn Starter Kit and AutoEarn Desktop. This branch adds a local-first API for lead records, AI-assisted agent tasks, quality-review drafts, and payment tracking.

## Current status

This is a **working foundation**, not a finished autonomous earning service. It does not yet scrape lead sources, connect to Upwork/Fiverr/Facebook, send messages, submit proposals, publish posts, deliver client files, or verify bank/mobile-wallet payments. Those require supported integrations, account authorization, platform-policy checks, and testing. No income is guaranteed.

## Run locally

1. Install Python 3.11+.
2. Create a virtual environment and install dependencies: `pip install -r requirements.txt`.
3. Set `OPENAI_API_KEY` in your operating-system environment (never commit it).
4. Optional: set `OPENAI_MODEL` (default: `gpt-4.1-mini`).
5. Run: `uvicorn autoearn_ai:app --host 127.0.0.1 --port 8000`.
6. Open `http://127.0.0.1:8000/docs` for the API interface.

Data is stored in `~/.autoearn/autoearn_ai.db` (or `AUTOEARN_DATA_DIR`). Back it up and keep it private.

## Agent roles

- Client Hunter / lead analyst: qualifies user-supplied leads (source discovery integration is a later phase).
- Scam Guard: risk checks are included in qualification instructions.
- Sales Agent: drafts truthful pitches.
- Work Creator: drafts sample deliverables.
- Quality Reviewer: checks output before approval.
- Client Manager: drafts replies and revision responses.
- Finance Manager: records amounts; payment verification remains a human check.
- Growth Manager: dashboard metrics and later conversion analysis.

## Autonomy and safety

AI can prepare, classify, draft, review, and organize tasks automatically once configured. External or consequential actions remain gated: platform applications, client messages, publishing, contractual commitments, final delivery, refunds, spending, and payment verification. This avoids account bans, unauthorized promises, privacy breaches, and false payment claims.

## Next phases

1. Add an accessible responsive dashboard and Windows/Android clients using this shared API.
2. Add permitted lead-source connectors with rate limits and provenance.
3. Add email/CRM connectors with least-privilege OAuth and explicit send approval.
4. Add platform-specific workflows only where automation is allowed.
5. Add job execution templates, file storage, revision tracking, and independently testable quality gates.
6. Add payment-provider read-only reconciliation where officially supported.

Target income: ৳50,000/month is a planning goal, not a forecast or guarantee.
