# Round 2 Submission Notes — VISION CODERS

## Project
BriefReady — Intelligent Project Clarity System

## Working project link
Add the deployed public URL after deployment. Test it in an incognito/private browser window.

## Source-code repository link
Add the repository URL after pushing this source code to GitLab, Bitbucket, Codeberg, or another accepted Git host. Ensure judges can access it.

## Features implemented in this MVP
1. Client request input with validation.
2. Backend request analysis endpoint.
3. Explicit feature extraction with source phrases.
4. Confirmed / Unclear / Missing classification.
5. Vague wording detection.
6. Missing deadline, pages, content ownership, budget and responsibility prompts.
7. Prioritized client clarification questions.
8. Deliverables checklist with completion tracking.
9. Editable brief.
10. Copy questions, copy brief, and download brief as text.
11. Responsive user interface and health endpoint.

## Technology and implementation
- Frontend: HTML5, CSS3, vanilla JavaScript.
- Backend: Python and Flask.
- Analysis: transparent rule-based extraction and classification in `analyzer.py`.
- Data format: JSON between frontend and backend.
- Hosting: deploy to a Python-compatible web host; add actual provider and URL after deployment.

## Changes from the Round 1 plan
The proposal mentioned React and an LLM API. This MVP uses vanilla HTML/CSS/JavaScript and Flask with a rule-based analyzer to prioritize a working end-to-end workflow within the build window and avoid depending on an unconfigured paid API key. This is a deliberate implementation adjustment, not a claim that an LLM integration is complete. A tested LLM-assisted analysis layer can be added in a later iteration.

## Three major Round 3 improvements
1. Add an optional LLM-assisted extraction layer with strict structured output, evidence checks, and human review.
2. Add client/team collaboration, approval status, and brief version history.
3. Add multilingual request analysis and configurable project templates.

## Before submitting
- Deploy and verify the live website URL.
- Push source code and verify repository access.
- Test the complete workflow on desktop and mobile.
- Update this document with actual live links and only the features that work.
- Add the team's correct contact details if the official form asks for them.
