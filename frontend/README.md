# Inquiry — frontend

React + Tailwind frontend for the autonomous research paper agent. Talks to
the FastAPI backend over REST + Server-Sent Events.

## Setup

```
npm install
npm run dev
```

Opens at http://localhost:5173. Make sure your FastAPI backend is already
running (default expected at http://127.0.0.1:8000 — start it with
`uvicorn backend.main:app --reload` from the project root).

If your backend runs on a different host/port, copy `.env.example` to `.env`
and set `VITE_API_BASE_URL` accordingly.

## What's here

- `src/App.jsx` — top-level state machine (idle → running → complete/error),
  wires the SSE progress stream to the UI.
- `src/components/AgentActivityRail.jsx` — the live "editorial log": each
  pipeline stage (crawling, drafting, reviewing, disproving, revising,
  finalizing, evaluating) renders as a marginal annotation, styled like an
  editor's pen marks on a manuscript. This is the signature visual element —
  it makes the adversarial revision loop (Reviewer vs. Disprover vs.
  Generator) visible while the paper is being built, instead of a generic
  spinner or progress bar.
- `src/components/ManuscriptView.jsx` — renders the finished paper as markdown
  inside a paper-styled card.
- `src/components/NotesPanel.jsx` / `ChatPanel.jsx` — slide-over panels for
  the Notes summary and the grounded Q&A chat, opened from the floating
  buttons that appear once a paper is complete.

## Build for production

```
npm run build
```

Outputs to `dist/`. Serve `dist/` behind any static host once you're ready
to deploy — the app itself just needs `VITE_API_BASE_URL` pointed at your
deployed backend at build time.
