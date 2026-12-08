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

### Verification (2026-12-08)

Verified by running:

- Backend tests (CI command above): baseline on the untouched template 58 passed; after the
  change **94 passed, 0 failed** (36 new in `backend/tests/api/routes/test_roles.py`), coverage 93%.
- Playwright: baseline 62 passed; after the change **63 passed, 0 failed** ("Create a superuser"
  now creates an admin via the role select; "All tabs are visible" now runs as a member, plus a new
  check that admins do not see the Danger zone tab).
- Frontend typecheck + build: `bun run build` inside the `backend` image build.
- Migration on a populated DB (manual, `psql`): at `fe56fa70289e` inserted an active and an
  inactive superuser and an active and an inactive regular user, each with an item →
  `alembic upgrade head` gave admin/admin/member/member, no manager, `is_active` and items
  unchanged, and the CHECK rejected an unknown role → set one user to manager →
  `alembic downgrade -1` gave `is_superuser` true only for the two former admins (manager → false)
  → `alembic upgrade head` again.
- Demo accounts are created by `prestart.sh` with `FASTAPI_ENV=development`, re-running it creates
  no duplicates, and `init_db` with `FASTAPI_ENV` unset created none.
- Browser (in-app browser, local stack): admin sees Admin + Metrics, Add User, row actions on
  others but not on their own row, no Danger zone; manager sees the users table with roles and
  no Add User or row actions, and the metrics page; `curl -X PATCH /users/{id}` with the
  manager's token → 403. Live revocation: with the manager's tab open on `/admin`, the admin
  demoted them via the API; on the next refetch the tab showed the toast "The user doesn't have
  enough privileges" and stayed signed in, the sidebar lost Admin/Metrics, and `/admin` and
  `/metrics` redirected to `/`. After the admin deactivated them, the next request got 401 and
  the tab returned to `/login`.

Not verified / known limits:

- `bun` is not installed on the host, so `bunx playwright test`, `bun run build` and
  `scripts/generate-client.sh` were not run on the host. Their Docker equivalents were used, and
  the client was regenerated with `openapi-ts` + biome inside the Playwright image.
- The "refocus the tab" refetch was triggered by emulating a hidden → visible
  `visibilitychange` in the page, because the browser pane could not be really hidden.
- The 401 logout and 403 toast appear only after TanStack Query's default 3 retries (several
  seconds). Retries were left unchanged.
- The migration has no automated test; it was checked by hand as described above.
- The demo member account was not used in the browser. The member UI was checked with the
  demoted manager, who had become a member.
- `PATCH /users/{id}` with an explicit `"role": null` or `"is_active": null` is not validated
  and would most likely fail on the NOT NULL column with a 500 (`is_active: null` already
  behaved this way in the template). Not tested.

Time spent on implementation: about 25 minutes (2026-12-08 17:03–17:28 UTC), not counting the
earlier spec, plan and review sessions.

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
