# Vornex Console

A full-stack business operations workspace with a React frontend and a Django REST API.

## Product modules

- Business overview with revenue trends and recent activity
- Customer and team directory with role and account status
- Product catalog, inventory and product detail
- Order management, fulfillment and payment status
- Project tracking and delivery progress
- Invoice status management
- Notifications and account preferences
- Responsive navigation, accessible forms and light/dark themes

## Visual system

The interface uses a deep ink foundation with signal coral as the primary action color. Mineral green, glacier blue and saffron provide restrained status and data accents. The landing hero is viewport-first on desktop, with responsive layouts for smaller screens.

## Architecture

```text
vornex-console/
├── src/                 React + TypeScript frontend
├── public/              Static assets and Pages SPA fallback
└── backend/              Django REST Framework API
    ├── config/           Settings, URLs and WSGI
    └── core/              Models, serializers, views and tests
```

Frontend requests pass through feature services and a shared API client. The backend owns authentication, authorization, validation, pagination and persistence.

## Stack

**Frontend**
- React 19, TypeScript, Vite
- React Router, TanStack Query
- Zod validation, Lucide icons
- Vitest and Testing Library

**Backend**
- Python 3.12, Django 5.2
- Django REST Framework
- JWT authentication
- PostgreSQL through psycopg
- WhiteNoise static asset handling

## Local development

### 1. Start the API

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
$env:DEMO_ADMIN_PASSWORD = 'choose-a-local-password'
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

The local demo administrator is `admin@vornex.dev`. Set the same local-only password in the ignored frontend `.env.development.local` file under `VITE_DEMO_ACCOUNTS`. No demo password is committed to source.

The seed command imports sample records and resets the local demo administrator password. Never run the demo seeder against a production database.

### 2. Start the frontend

In a second terminal:

```powershell
npm ci
npm run dev
```

The ignored local `.env.development.local` points the frontend to `/api`; Vite proxies those requests to the local Django server. Demo login controls are enabled only in that local file.

### 3. Quality checks

Frontend:

```bash
npm run typecheck
npm run lint
npm run test:run
npm run build
```

Backend:

```bash
cd backend
python manage.py check
python manage.py test
```

## API overview

- `POST /api/auth/login`
- `GET/PATCH /api/auth/me`
- `GET /api/dashboard/overview`
- `GET /api/dashboard/activity`
- `GET /api/analytics/overview?range=7d|30d|90d`
- `GET/POST/PATCH/DELETE /api/products`
- `GET/POST/PATCH/DELETE /api/projects`
- `GET/PATCH /api/orders`
- `GET/PATCH /api/invoices`
- `GET/POST/PATCH/DELETE /api/users` (mutations restricted to administrators)
- `GET /api/notifications`
- `POST /api/notifications/read-all`
- `GET /api/health`

Paginated resources return `data` plus `meta.page`, `meta.pageSize`, `meta.total` and `meta.totalPages`.

Traffic attribution is intentionally empty until a real analytics source is connected; the API does not fabricate visitor or referral figures.

## Deployment architecture

### Frontend — Cloudflare Pages

- Root directory: repository root
- Framework preset: Vite
- Build command: `npm run build`
- Build output directory: `dist`
- Node version: `22.22.2`
- Environment variables:
  - `VITE_API_URL=https://YOUR-ETHIODEPLOY-HOST/api`
  - `VITE_ENABLE_MOCK_API=false`
  - `VITE_SHOW_DEMO_LOGIN=false`
  - Do not set `VITE_DEMO_ACCOUNTS` in production.

The `public/_redirects` file provides the SPA fallback for client-side routes.

### Backend — EthioDeploy

- Root directory: `backend`
- Builder: Nixpacks
- Python: 3.12.10
- Start command is defined in `backend/nixpacks.toml` and `backend/Procfile`.
- Health check: `/api/health`

Required environment variables:
- `DJANGO_SECRET_KEY` — long, random secret
- `DJANGO_DEBUG=false`
- `DJANGO_ALLOWED_HOSTS` — the backend hostname, without scheme
- `CORS_ALLOWED_ORIGINS` — the Cloudflare Pages origin
- `CSRF_TRUSTED_ORIGINS` — the HTTPS backend origin
- `DATABASE_URL` — Neon PostgreSQL connection string

Create the first production administrator through Django's `createsuperuser` command after the service is connected to Neon. Never run the local demo seeder against a production database.

### Database — Neon

Use the PostgreSQL connection string with SSL enabled. Keep the connection string only in EthioDeploy environment settings; never commit it. For higher concurrency, use Neon's pooled endpoint for the web process and the direct endpoint for one-off migration or maintenance tasks when the deployment platform supports a separate release command.

## Source and license

This project builds on [Vital Admin by Miftah-Fentaw](https://github.com/Miftah-Fentaw/React-admin-template), used under its MIT license. The original `LICENSE` notice is retained.

The Vornex Console redesign, Django backend integration and application-specific implementation are maintained by Vornex.
