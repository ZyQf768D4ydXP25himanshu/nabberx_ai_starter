# Nabberx AI Software Intelligence — MVP Starter

A standalone, embeddable MVP with two workflows:
1. Software selection and comparison.
2. Existing-software troubleshooting.

## Architecture
- Frontend: responsive vanilla HTML/CSS/JavaScript (easy to embed or later replace with React)
- Backend: FastAPI
- Database: PostgreSQL in Docker; SQLite can be used locally
- AI: OpenAI Responses API, with deterministic fallback when no API key is configured
- Catalogue search: structured keyword/category matching in the MVP
- Future extension: pgvector/RAG over approved vendor documentation and Nabberx SOPs

## Important product boundaries
This MVP provides advisory recommendations only. It does not scan production systems, change configurations, execute commands, reset accounts, or claim that a root cause is confirmed. Troubleshooting results are hypotheses that must be validated. Do not upload passwords, API keys, personal data, customer secrets, or production logs containing sensitive information.

Before production deployment, add authentication/SSO, rate limiting, CSRF protections where applicable, audit retention policies, tenant isolation, encryption/backups, monitoring, and a security review. Restrict CORS to the exact Nabberx origins.

## Run locally (Python)
Requires Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

The app runs with SQLite and a sample catalogue even without an OpenAI key. For AI-generated analysis, set `OPENAI_API_KEY` and `OPENAI_MODEL` in `backend/.env`.

## Run with Docker (PostgreSQL)
From the project root:

```bash
docker compose up --build
```

Open http://localhost:8000

The compose file configures PostgreSQL and the backend. The first startup creates tables and seeds sample catalogue entries.

## API endpoints
- `GET /api/health`
- `GET /api/software?category=ERP&q=manufacturing`
- `POST /api/advisor`
- `POST /api/diagnostics`

Interactive API docs: `/docs`

## Example advisor request
```json
{
  "industry": "Manufacturing",
  "company_size": "201-500",
  "user_count": 300,
  "budget": "INR 10 lakh annually",
  "deployment": "Cloud or on-premise",
  "requirements": ["inventory", "production", "finance", "procurement"],
  "description": "We need an ERP for a mid-sized manufacturing company."
}
```

## Example diagnostic request
```json
{
  "software_name": "Microsoft 365",
  "category": "Business Software",
  "environment": "Windows 11, Microsoft 365 desktop apps",
  "error_message": "Outlook cannot connect to the mail server",
  "symptoms": "Outlook stays disconnected for multiple users",
  "business_impact": "Email access disrupted for 20 employees",
  "scope": "Multiple users"
}
```

## WordPress integration
For a first integration, deploy this app on a Nabberx-controlled subdomain, for example `ai.nabberx.com`, after DNS, TLS and hosting are approved. Embed it in a WordPress page using an iframe:

```html
<iframe
  src="https://ai.nabberx.com"
  title="Nabberx AI Software Intelligence"
  loading="lazy"
  style="width:100%;min-height:900px;border:0;border-radius:16px"
></iframe>
```

Configure the backend `CORS_ORIGINS` with the exact WordPress origin, e.g. `https://www.nabberx.com`. The iframe itself does not require browser access to the API if the frontend and API are served from the same origin. Configure `ALLOWED_HOSTS`/reverse proxy and HTTPS before production. Do not expose the OpenAI key in WordPress, JavaScript, or HTML.

## Catalogue quality
The seeded products are examples to demonstrate the workflow, not endorsements or verified price/feature claims. Replace or enrich them with a reviewed catalogue. Each production product record should include vendor source URLs, checked date, licensing model, supported deployment, features, integrations, industry fit, limitations and verification owner.

## Suggested next milestones
1. Add admin-only catalogue CRUD and CSV import.
2. Add verified sources and source citations in recommendation reports.
3. Add pgvector and ingestion pipeline for approved PDFs/SOPs.
4. Add user authentication, organization/tenant model and case history.
5. Add ticketing integration only after explicit approval and scoped credentials.
6. Add evaluation datasets and human review for high-impact recommendations.
