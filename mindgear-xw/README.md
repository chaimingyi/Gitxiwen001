# MindGear XW

MindGear XW is a rebuilt MVP for Xiwen's AI reading and structured-thinking coach.

The old Streamlit prototype in the parent folder is kept only as an exploration record. This folder is the new implementation starting point.

## MVP Phase 1

Phase 1 focuses on paste-text input only:

1. Paste source text.
2. Analyze the source with OpenAI.
3. Generate interactive questions.
4. Highlight evidence in the source.
5. Unlock mind map nodes.
6. Guide final short responses with Answer Track.
7. Produce a Chinese parent report.

PDF, Word, and public URL extraction are planned for Phase 2.

## Structure

```text
mindgear-xw/
  backend/
  frontend/
  prompts/
  schemas/
  docs/
```

## Local Setup

When network is available, you can run:

```bash
zsh scripts/bootstrap_when_online.sh
```

This installs backend dependencies and frontend packages. If `npm`/`pnpm` is missing, install Node.js with npm from [nodejs.org](https://nodejs.org/) first, then rerun the script.

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Phase 1 Endpoint Flow

The frontend Phase 1 flow calls:

1. `POST /api/source/parse`
2. `POST /api/source/analyze`
3. `POST /api/session/start`
4. `POST /api/session/answer`
5. `POST /api/report/session`

By default, MindGear XW requires OpenAI analysis and will not silently replace it with fallback output. Keep fallback disabled for real learning sessions:

```bash
MINDGEAR_ALLOW_FALLBACK=false
```

When fallback is disabled, OpenAI failures return a clear error instead of silently generating low-quality fallback questions.

For isolated development only, fallback can be enabled with:

```bash
MINDGEAR_ALLOW_FALLBACK=true
```

## Environment Notes

This project requires a JavaScript package manager such as `npm`, `pnpm`, or `yarn` to run the frontend.

The current workspace may have Node.js without npm. In that case, install or expose npm before running `npm install`.
