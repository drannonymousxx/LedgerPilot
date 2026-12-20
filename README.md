# LedgerPilot

LedgerPilot is an AI-assisted financial ledger application structured as a monorepo containing a FastAPI backend and a Next.js 15 frontend.

## Repository Structure

```
ledgerpilot/
├── apps/
│   ├── web/   # Next.js 15 App Router (TypeScript + Tailwind CSS)
│   └── api/   # FastAPI (Python + SQLAlchemy + Alembic)
├── docker-compose.yml # PostgreSQL 16 service
├── .env.example
└── README.md
```

## Quick Start Guide

### 1. Prerequisites
- Docker & Docker Compose
- Python 3.10+
- Node.js 22+ & npm

### 2. Start PostgreSQL Database
```bash
docker-compose up -d
```

### 3. Setup and Run Backend API (`apps/api`)
1. Change directory to `apps/api`:
   ```bash
   cd apps/api
   ```
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create an ignored `.env` file in this directory using the backend entries from the root `.env.example`. Configure your Supabase Auth project and optionally Gemini. The PostgreSQL connection in the example is for local development.
5. Run database migrations:
   ```bash
   alembic upgrade head
   ```
6. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   The API will be available at `http://localhost:8000`. Health check endpoint: `http://localhost:8000/health`.

### 4. Setup and Run Frontend Web App (`apps/web`)
1. Change directory to `apps/web`:
   ```bash
   cd apps/web
   ```
2. Install dependencies:
   ```bash
   npm ci
   ```
3. Create an ignored `.env.local` file with the frontend entries from the root `.env.example`. Use your own Supabase project URL and publishable key and set `NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`.
4. Start the Next.js development server:
   ```bash
   npm run dev
   ```
   The web application will be available at `http://localhost:3000`. Navigate to `http://localhost:3000/dashboard` to check the API connection status.

## Security and data handling

- The examples in `demo-data/` are fictional. Keep real transaction exports, customer records, database backups, and credentials in private storage.
- Keep `DATABASE_URL`, `GEMINI_API_KEY`, and `SUPABASE_JWT_SECRET` server-side. Only the Supabase publishable or legacy anon key may be used in the browser.
- For a hosted deployment, set `ENVIRONMENT=production`, configure a dedicated PostgreSQL credential, use HTTPS for Supabase, and restrict CORS to the actual frontend origin. Keep `ALLOW_UNVERIFIED_JWT=false`.
- Verify that Supabase Data API access is disabled for backend-only tables or protected by row-level security and least-privilege grants.
- Gemini categorization sends transaction IDs, vendors, amounts, descriptions, and category names to Google's API when configured. Use synthetic transactions for the public demo and obtain authorization before processing private financial data.
- Workspace join codes and passwords are sensitive. Share them with intended teammates only. New passwords require at least 12 characters. Owners and administrators can assign administrator access through email invitations.
- Imports are limited to 5 MB, 500 transactions and three requests per minute by default. Set billing and request quotas on the Gemini project used by any public demo.
- Use a dedicated, disposable environment for QA scripts, which may create and delete database records.
