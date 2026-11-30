# AI Recruitment Assistant — Frontend

React (Vite) dashboard for the AI Recruitment Assistant platform: resume
uploads, candidate management, AI screening & shortlisting, interview
scheduling, reports, and an AI-powered HR knowledge assistant (RAG).

## Requirements
- Node.js 18+
- The backend running at `http://127.0.0.1:8000` (see `../backend/README.md`)

## 1. Install

```bash
cd frontend
npm install
```

## 2. Run

```bash
npm run dev
```

Open the URL Vite prints (default `http://localhost:5173`).

## 3. Build for production

```bash
npm run build
npm run preview   # serve the production build locally
```

## Features
- Dashboard with hiring metrics
- Resume upload (drag & drop)
- Candidate list & profile pages
- AI screening & AI shortlist
- Interview management
- Candidate & summary reports
- **HR Assistant** — chat with a RAG-powered assistant that answers
  questions from your company's hiring documents

## Project structure

```
frontend/
├── src/
│   ├── pages/        # One component per route/screen
│   ├── components/   # Shared UI building blocks (sidebar, dashboard cards, etc.)
│   ├── services/      # Axios API clients, one per backend resource
│   ├── styles/        # Per-page/component CSS
│   └── routes.jsx     # Route definitions
└── public/
```

## Notes
- The API base URL is set in `src/services/api.js`. Change it there if your
  backend runs on a different host/port.
