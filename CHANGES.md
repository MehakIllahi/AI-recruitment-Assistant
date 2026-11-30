# Cleanup summary

No UI, styling, or working feature was changed. Only unused code and unused APIs were removed.
Verified: frontend `vite build` passes, backend compiles, every remaining import resolves,
and the API list was compared before/after (84 -> 59 endpoints; nothing added, nothing renamed).

## Removed APIs (25 endpoints, none called by the frontend)
- /decision/* (process, approve, reject, pipeline, top-candidates)
- /hr/* (approve, reject, resend-email - resend-email also crashed)
- /shortlist/* (4 endpoints)
- /feedback/ (GET, POST), /evaluation/, /score/ (fake demo data), /search/ (crashed), /calendar/schedule
- /history/{candidate_id}, /rag/search, /email/reset/{id}
- /screening/approve|reject (frontend uses /email/hr/approve|reject instead)
- /interview/ (POST legacy duplicate of /interview/schedule), /interview/candidates

## Removed backend files
routes: feedback, evaluation, scoring, search, calendar, shortlist, decision, hr, history
services: decision, email_generator, matching, screening, vector, scoring, evaluation, feedback, shortlist
models: feedback, score | schemas: 9 unused files | create_tables.py | templates/ | vector_db/
Also: unused functions (parse_resume, generate_score_breakdown, get_candidates_for_interview,
extract_job_title copy), duplicate imports in ai/matcher.py, pypdf in requirements.txt.
ai/embedding.py now reuses services/embedding_service.py, so the embedding model loads once, not twice.

## Removed frontend files
components: ActivityPanel, CandidateCard, CandidateFilter, CandidateModal, DecisionCard, DecisionTable,
MatchTable, SearchBar, Header, dashboard/* (5), reports/CandidateTimeline, ReportRow, TimelineModal,
shortlist/CandidateGrid, shortlist/FilterBar
services: decisionApi, hrApi, shortlistApi, screeningService
styles: App.css, activity, aiScreening, analysis, candidateTable, card, decision, header, hrDashboard, uploadResume (none were imported)
public/icons.svg, unused `import Header` in main.jsx.

## NOT in this zip (copy from your own project)
.env, credentials/, recruitment.db, uploads/ resumes, chroma_db/, venv/, node_modules/.
These hold secrets and personal data. Keep your existing copies in place and copy these folders over.
Rotate the API keys and Gmail password that were inside the zip you uploaded.

## Still unchanged on purpose (bugs and risks I did not touch)
Missing login checks on HR endpoints, role=hr self-registration, GET /reports/stats missing,
60/40 vs 70/50 score tiers. See Part 10 of the guide.
