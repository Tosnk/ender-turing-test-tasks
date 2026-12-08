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

`is_superuser` is replaced by a `role` column. The migration maps superusers to **admin** and
everyone else to **member** (no managers; `is_active` and other data unchanged). Downgrade maps
admin back to superuser; **managers become regular users**.

**Demo accounts** (created only when `FASTAPI_ENV=development`, set by `compose.override.yml`,
which production must not use): admin = `FIRST_SUPERUSER` / `FIRST_SUPERUSER_PASSWORD` from `.env`;
`manager@example.com` and `member@example.com`, both with password `demo-password`.

All rules live in `backend/app/core/permissions.py`; the frontend reads the `permissions` list
from `GET /api/v1/users/me`.

| Capability | Admin | Manager | Member |
|------------|:-----:|:-------:|:------:|
| Own profile, password, own items | ✓ | ✓ | ✓ |
| Delete own account | | ✓ | ✓ |
| List / view users (`users:read`) | ✓ | ✓ | |
| Metrics page, `GET /metrics/` (`metrics:read`) | ✓ | ✓ | |
| Create / edit / delete users, set role or active status (`users:manage`) | ✓ | | |
| Other users' items (`items:manage_all`) | ✓ | | |
| Test email, password-recovery HTML (`admin:utils`) | ✓ | | |

- Role and active status are read from the DB on every request, so changes apply to the user's
  next request with an existing token. **401** = session gone (bad token, deleted or inactive
  user) → logout; **403** = not allowed → error toast, session kept.
- An admin cannot change their own role or active status or delete themselves, so an active
  admin always remains. Signup, `PATCH /users/me` and the dev-only private API never set a role.

**Assumptions:** "admin-only utilities" are the former superuser-only endpoints; managers see all
users; admins may change other admins (only self-actions are blocked); metrics is a count stub.

**Commands:** the stack does not migrate on its own: run
`docker compose run --rm backend bash scripts/prestart.sh` after starting it. `bash scripts/test.sh`
collects 0 tests on the upstream template (`backend/Dockerfile` does not copy `tests/`), so the
backend tests were run with the CI command:
`docker compose up -d --wait db mailpit && cd backend && uv run bash scripts/prestart.sh && uv run bash scripts/tests-start.sh`.
Playwright was run as in CI: `docker compose run --rm playwright bunx playwright test`.

### Verification (2026-12-08)

- Backend tests: 58 passed before → **96 passed** after (38 new in `test_roles.py`), coverage 93%.
  Playwright: 62 passed before → **63 passed** after.
- Migration checked by hand on a populated DB: upgrade, rollback with a manager, and upgrade again
  gave the expected roles and `is_superuser` values, with active status and items unchanged.
- Browser check per role on the local stack: admin, manager and demoted member views, a 403 for a
  manager's `PATCH`, the 403 toast after demotion while signed in, and logout after deactivation.

Not verified / known limits:

- `bun` is not installed on the host: `bunx playwright test`, `bun run build` and
  `scripts/generate-client.sh` ran only through their Docker equivalents.
- The tab-refocus refetch was emulated (`visibilitychange`); the 401 logout and 403 toast appear
  only after TanStack Query's default 3 retries.
- No automated migration test; the demo member account was not used in the browser (the member
  UI was checked with a demoted manager).

Time spent: 1 h 38 min in total for both tasks (analysis, planning, implementation, review and verification).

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
