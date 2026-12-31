# TaskFlow

TaskFlow is a small multi-user to-do list web app. It serves a vanilla JavaScript
single-page frontend and a FastAPI JSON API from the same application. Auth0
provides user sign-in and issues the access tokens verified by the API.

## Live app

Open TaskFlow at <https://gthub-tech.vercel.app/>. Sign up or log in to manage
your personal lists and tasks.

## Stack

- Python 3.11+
- FastAPI and SQLModel
- SQLite for local development; PostgreSQL for persistent deployments
- Auth0 SPA SDK for login and PyJWT for API token verification
- Static HTML, Tailwind CSS, and vanilla JavaScript
- Vercel Python runtime

## Project layout

```text
app/
  api/routes/       API endpoints
  core/             Settings and Auth0 JWT verification
  db/               SQLModel engine and sessions
  models/           Database tables
  schemas/          Request and response models
  main.py           FastAPI application and static frontend
static/
  index.html        Single-page frontend
  css/              Tailwind input and generated stylesheet
  vendor/           Locally built Auth0 and Lucide browser bundles
tests/              API and authentication tests
migrations/         Alembic schema migrations
main.py             Vercel entry point
vercel.json         Vercel routing configuration
```

## Local development

You need Python 3.11+, Node.js 22+, and npm.

Create and activate a virtual environment, install dependencies, and configure
the environment:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
npm ci
npm run build
cp .env.example .env
```

Set `AUTH0_DOMAIN`, `AUTH0_CLIENT_ID`, and `AUTH0_API_AUDIENCE` in `.env` using
your Auth0 tenant and API. The client ID is public; do not add an Auth0 client
secret to this single-page app. If Auth0 is not configured, the app still starts,
but sign-in and protected API operations are unavailable.

Run the app and tests:

```sh
alembic upgrade head
uvicorn app.main:app --reload
```

In another terminal, run the tests:

```sh
pytest
```

Open <http://localhost:8000>. The API documentation is available at
<http://localhost:8000/docs>.

## Deployment

The GitHub Actions deployment job runs on pushes to `main` only when the
repository variable `ENABLE_VERCEL_DEPLOY` is set to `true`. Add these GitHub
repository secrets for the deployment job:

- `VERCEL_TOKEN`
- `VERCEL_ORG_ID`
- `VERCEL_PROJECT_ID`
- `DATABASE_URL` (the production PostgreSQL connection string, used for migration)

Configure these runtime environment variables in the Vercel project:

- `AUTH0_DOMAIN`
- `AUTH0_CLIENT_ID`
- `AUTH0_API_AUDIENCE`
- `DATABASE_URL`

The GitHub `DATABASE_URL` secret and the Vercel `DATABASE_URL` runtime variable
must point to the same database.
Use a persistent PostgreSQL database for deployment. `DATABASE_URL` may use
`postgresql://` or `postgres://`; the app selects the psycopg driver. The local
SQLite default is suitable for development, but a serverless filesystem is not
a persistent database.

The Auth0 application must allow the deployed origin as a callback, logout, and
web origin. Its API audience must match `AUTH0_API_AUDIENCE`.
Disable Vercel's separate Git integration deployment if using the GitHub Actions
workflow, so migrations and deployments remain ordered.

## Current limitations

- The initial migration creates the current schema. If an existing database
  predates this migration, back it up and compare its schema before deploying.
  Alembic cannot infer or transform arbitrary legacy schemas; only stamp an
  existing database after verifying that it already matches the migration.
- Vercel deployment is opt-in and requires repository secrets and variables.
