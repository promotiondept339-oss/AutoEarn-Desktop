# AutoEarn AI

AutoEarn AI brings together the earlier **Freelance AI Android WebView**, **AutoEarn Desktop tracker**, and the **AutoEarn Starter Kit agent roles** in one repository.

## Project components

- `autoearn_ai.py`: shared local-first API, SQLite records, AI drafting and agent-task endpoints.
- `dashboard.html`: responsive web dashboard used by Windows and Android clients.
- `desktop_launcher.py`: Windows launcher for the shared API and dashboard.
- `android/`: Android WebView client. Configure it with the HTTPS URL of a deployed AutoEarn AI server.
- `autoearn.py`: original Windows lead/income tracker, retained for continuity.
- `prompts/AGENT_ROLES.md`: consolidated AI team instructions.

## Start the local Windows/web version

Install Python 3.11+, then:

```bash
pip install -r requirements.txt
set OPENAI_API_KEY=your_key_here
uvicorn autoearn_ai:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. On Windows, the CI-built `AutoEarn-AI.exe` launcher starts the local server and opens the dashboard.

## Android

Build using the **Build and verify AutoEarn AI** workflow. On first launch, enter the HTTPS URL of a deployed server. The Android client and Windows server are not automatically connected across the internet until hosting, TLS, authentication, and account setup are completed.

## Important limitations

This is an integration foundation, not a fully autonomous production service. It currently records leads, creates AI drafts, and tracks payments. It does not yet discover leads from external services, send outreach, submit marketplace proposals, publish social posts, deliver paid work, or reconcile payments with a bank. External actions and payment verification must not be automated without an authorized, supported integration and proper safeguards.

Never commit API keys or passwords. A monthly goal of ৳50,000 is a target, not a promise of income.
