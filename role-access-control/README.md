# Full Stack FastAPI Template

[![Test Docker Compose](../../actions/workflows/test-docker-compose.yml/badge.svg)](../../actions/workflows/test-docker-compose.yml)
[![Test Backend](../../actions/workflows/test-backend.yml/badge.svg)](../../actions/workflows/test-backend.yml)

## Technology Stack and Features

- ⚡ [**FastAPI**](https://fastapi.tiangolo.com) for the Python backend API.
  - 🧰 [SQLModel](https://sqlmodel.tiangolo.com) for the Python SQL database interactions (ORM).
  - 🔍 [Pydantic](https://docs.pydantic.dev), used by FastAPI, for the data validation and settings management.
  - 💾 [PostgreSQL](https://www.postgresql.org) as the SQL database.
- 🚀 [React](https://react.dev) for the frontend.
  - 🧩 Built into the backend application and served by FastAPI on the same domain as the API.
  - 💃 Using TypeScript, hooks, [Vite](https://vitejs.dev), and other parts of a modern frontend stack.
  - 🎨 [Tailwind CSS](https://tailwindcss.com) and [shadcn/ui](https://ui.shadcn.com) for the frontend components.
  - 🤖 An automatically generated frontend client.
  - 🧪 [Playwright](https://playwright.dev) for end-to-end testing.
  - 🦇 Dark mode support.
- ☁️ [FastAPI Cloud](https://fastapicloud.com) for deployment.
- 🐋 [Docker Compose](https://www.docker.com) for local services and self-hosted deployment.
  - 📞 [Traefik](https://traefik.io) as a reverse proxy with automatic HTTPS.
- 🔒 Secure password hashing by default.
- 🔑 JWT (JSON Web Token) authentication.
- 📫 Email-based password recovery.
- ✉️ [React Email](https://react.email) for email templates.
- 📬 [Mailpit](https://mailpit.axllent.org) for local email testing during development.
- ✅ Tests with [Pytest](https://pytest.org).
- 🏭 CI (continuous integration) and CD (continuous deployment) based on GitHub Actions.

### Dashboard Login

![Dashboard login screenshot](img/login.png)

### Dashboard - Admin

![Admin dashboard screenshot](img/dashboard.png)

### Dashboard - Items

![Items dashboard screenshot](img/dashboard-items.png)

### Dashboard - Dark Mode

![Dark mode dashboard screenshot](img/dashboard-dark.png)

### React Email Templates

![Email templates screenshot](img/react-email.png)

### Mailpit - Local Email Testing

![Mailpit screenshot](img/mailpit.png)

### Interactive API Documentation

![API docs](img/docs.png)

## Role-Based Access (Admin / Manager / Member)

The old `is_superuser` flag is replaced by a `role` column. The Alembic migration maps every
superuser to **admin** and everyone else to **member** (nobody becomes manager; `is_active` and all
other data are unchanged). Downgrade maps admin back to superuser; **managers become regular users**.

### Demo accounts (local development only)

Created on startup only when `FASTAPI_ENV=development`, which `compose.override.yml` sets.
Production must not use `compose.override.yml`.

| Role | Email | Password |
|------|-------|----------|
| Admin | `FIRST_SUPERUSER` from `.env` (`admin@example.com`) | `FIRST_SUPERUSER_PASSWORD` from `.env` |
| Manager | `manager@example.com` | `demo-password` |
| Member | `member@example.com` | `demo-password` |

### Permission matrix

All rules live in `backend/app/core/permissions.py`; the frontend only reads the `permissions`
list returned by `GET /api/v1/users/me`.

| Capability | Admin | Manager | Member |
|------------|:-----:|:-------:|:------:|
| Own profile, password, own items | ✓ | ✓ | ✓ |
| Delete own account | | ✓ | ✓ |
| List / view users (`users:read`) | ✓ | ✓ | |
| Metrics page and `GET /metrics/` (`metrics:read`) | ✓ | ✓ | |
| Create / edit / delete users, set role or active status (`users:manage`) | ✓ | | |
| Other users' items (`items:manage_all`) | ✓ | | |
| Test email, password-recovery HTML (`admin:utils`) | ✓ | | |

- Role and active status are read from the database on every request, so a role change,
  deactivation or deletion applies to the user's next request with an existing token.
- **401** = session gone (bad token, deleted or inactive user) → the UI logs out.
  **403** = not allowed → the UI shows an error and keeps the session.
- An admin cannot change their own role or active status, or delete themselves, so at least one
  active admin always remains. Signup, `PATCH /users/me` and the dev-only private API always
  produce or keep a member.

### Assumptions

- "Admin-only utilities" are the endpoints that were superuser-only (test email,
  password-recovery HTML preview).
- Managers see all users; admins may edit, demote, deactivate or delete other admins (only
  self-actions are blocked).
- The metrics page is a simple count stub (no charts, history or exports).

### Commands

- Apply migrations after starting the stack (the stack does not migrate on its own):
  `docker compose run --rm backend bash scripts/prestart.sh`.
- Backend tests: `bash scripts/test.sh` collects 0 tests on the untouched upstream template
  (`backend/Dockerfile` does not copy `tests/` into the image). The tests were run with the CI
  command instead, against the compose database:
  `docker compose up -d --wait db mailpit && cd backend && uv run bash scripts/prestart.sh && uv run bash scripts/tests-start.sh`.
- Playwright was run as in CI: `docker compose run --rm playwright bunx playwright test`.

## How to Use It

Click the **Use this template** button at the top of this page to create a new repository.

## Backend Development

Backend docs: [backend/README.md](./backend/README.md).

## Frontend Development

Frontend docs: [frontend/README.md](./frontend/README.md).

## Deployment

FastAPI Cloud deployment: [deployment.md](./deployment.md).

Self-hosted deployment with Docker Compose: [deployment-docker-compose.md](./deployment-docker-compose.md).

## Development

General development docs: [development.md](./development.md).

This includes the local FastAPI and Vite workflow, Docker Compose services, `.env` configuration, and more.

## Release Notes

Check the file [release-notes.md](./release-notes.md).

## License

The Full Stack FastAPI Template is licensed under the terms of the MIT license.
