# BriefReady — Round 3 Delivery Notes

Team: VISION CODERS  
Project: BriefReady — Intelligent Project Clarity System

## Four improvement areas: commitment versus delivered status

### 1. Evidence-grounded requirement analysis
**Committed:** Add an optional LLM-assisted layer, structured output, evidence checks, explicit unknowns, and human approval.  
**Delivered in this build:** Existing rule-based extraction retains matching source sentences for detected requirements, separates Confirmed / Unclear / Missing, and labels output as a draft requiring human review.  
**Not yet delivered:** A connected LLM provider, model-based confidence scoring, and automated source-span verification. This is not represented as completed.

### 2. Client/team review and brief history
**Committed:** Review links, comments, approval/request-changes actions, and version history.  
**Delivered in this build:** Signed-in project owners can save briefs, add feedback comments, change status among Draft / Awaiting client / Approved / Changes requested, and save numbered brief versions.  
**Not yet delivered:** Public client share links and role-based access for external clients. Current records are private to the owner account.

### 3. Multilingual support and project templates
**Committed:** Multilingual analysis and reusable templates for common project types.  
**Delivered in this build:** Reusable prompt scaffolds for general projects, websites, e-commerce, mobile apps, and internal tools; English/Telugu interface preference selector.  
**Not yet delivered:** Actual Telugu translation or multilingual requirement analysis. Analysis output remains English.

### 4. Account access and personal dashboard (additional improvement)
**Additional improvement:** Add a secure entry point and personal project workspace.  
**Delivered in this build:** Email/password signup and login with password hashing, session-based access, dashboard, saved projects, and optional Google/Microsoft OAuth integration points.  
**Configuration required:** Google and Microsoft sign-in need provider app registration, callback URLs, and private client credentials. Without those credentials the provider buttons show a setup notice; email/password authentication remains available.

## Technical architecture
Browser (HTML/CSS/vanilla JS) → Flask routes and JSON API → rule-based analyzer (`analyzer.py`) → SQLite persistence for users, projects, comments, and versions. Authlib handles optional OAuth flows; Werkzeug provides password hashing. The `/health` route supports basic deployment checks.

## Team contributions
- **AVINASH — Team Lead / Integration:** project coordination, frontend experience, connecting frontend and backend, integration checks, deployment and final submission coordination.
- **HUSSAIN — Backend:** Flask routes, request validation, persistence integration, authentication flow and backend reliability checks.
- **AKILA — Analysis & QA:** requirement extraction/classification rules, evidence phrase checks, vague wording and missing-field test cases.
- **VARSHITHA — Product & UX QA:** brief output, client clarification questions, templates/checklist review, usability checks across login, dashboard and project review pages.

These are role allocations for the team. The team should update them to match each member's actual work and retain evidence of individual contributions.

## Testing checklist (run and record actual results before submission)
1. Create a new account with a valid email and password of at least 8 characters.
2. Log out, then log in with the same credentials.
3. Submit a request shorter than 12 characters and confirm validation rejects it.
4. Analyze a normal project request; verify confirmed items show source phrases and missing/unclear items appear separately.
5. Save the brief; confirm it appears on the dashboard.
6. Open the saved project, add a comment, change its status, and save a new version.
7. Confirm version history shows the saved versions.
8. Check the layout on desktop and mobile widths.
9. Visit `/health` and confirm JSON status is `ok`.
10. Test Google/Microsoft sign-in only after configuring real OAuth credentials and callback URLs.

Do not report a test as passed until a team member has run it and recorded the result.

## Product roadmap
**Next release:** Connect a carefully evaluated LLM provider with schema validation, evidence-span verification, and human approval; add Telugu translation and multilingual source analysis; implement client invitations and access permissions.  
**Following release:** Managed PostgreSQL, email verification, password reset, CSRF protection, rate limiting, audit logs, accessibility review, automated tests, and export to PDF.  
**Longer term:** Organization workspaces, reusable industry templates, integrations with project-management tools, analytics on scope changes, and deployment monitoring.
