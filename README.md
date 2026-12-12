# BriefReady — VISION CODERS (Round 3 build)

BriefReady turns client project requests into reviewable project briefs. This build adds account access, a personal dashboard, saved projects, review status, comments, and brief version history to the existing Flask rule-based analyzer.

## Features in this build
- Email/password signup and login (passwords stored as Werkzeug password hashes).
- Optional Google and Microsoft/Outlook OAuth sign-in. Provider credentials and redirect URIs must be configured before these buttons can authenticate users.
- Personal dashboard with saved projects and status counts.
- Requirement extraction with source phrases, unclear wording, missing decisions, clarification questions, and deliverables checklist.
- Save a project brief, add comments, change review status, and save new brief versions.
- Project templates for general, website, e-commerce, mobile, and internal-tool requests.
- Responsive sign-in, dashboard, workspace, and project review pages.

## Technology
Python, Flask, SQLite, Authlib, Werkzeug password hashing, HTML5, CSS3, and vanilla JavaScript. The requirement analyzer remains rule-based; it is not an LLM integration. The language selector is a UI preference only in this build; analysis output remains English. Do not describe it as completed multilingual translation.

## Run in VS Code
1. Extract this ZIP.
2. Open the extracted `briefready_round3` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Set a development secret key in the terminal (PowerShell): `$env:SECRET_KEY="use-a-long-random-value"`
7. Run: `python app.py`
8. Open `http://127.0.0.1:5000`.

The SQLite database `briefready.db` is created automatically on first run. Keep it private; do not commit real user data to GitHub.

## Google and Microsoft sign-in setup
1. Register an OAuth application with Google Cloud Console and/or Microsoft Entra admin center.
2. Add the exact callback URL for your deployed domain: `/oauth/google/callback` and/or `/oauth/microsoft/callback`.
3. Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `MICROSOFT_CLIENT_ID`, and `MICROSOFT_CLIENT_SECRET` as private environment variables on the hosting provider.
4. Set a strong `SECRET_KEY` and `COOKIE_SECURE=1` in production.
5. Restart/redeploy and test in a private browser window.

Without provider credentials, the social sign-in links intentionally show a setup message. Email/password signup and login can still be tested locally.

## Deployment
Build command: `pip install -r requirements.txt`
Start command: `gunicorn app:app`
Set environment variables in the host dashboard. Use persistent storage for `briefready.db`; otherwise a host restart/redeploy may reset local SQLite data. For a multi-user production system, migrate to managed PostgreSQL, add CSRF protection, email verification, password reset, rate limiting, and a formal client invitation/permission model.

## Honest current limitations
- Analysis is rule-based and English-oriented; no external LLM API is connected.
- Telugu option changes the UI preference message only; it does not translate analysis yet.
- Project records and comments are private to the account that created them. A real client-sharing link and multi-user collaboration permissions remain future work.
- Google/Microsoft sign-in requires external OAuth app registration and secrets.
