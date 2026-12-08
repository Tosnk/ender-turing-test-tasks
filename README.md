# Ender Turing — Full-Stack Developer Test Tasks

Two independent tasks, each in its own folder with its own README, commands and
verification notes.

| Folder | Task |
|--------|------|
| [`role-access-control/`](role-access-control/) | Role-aware access control (admin / manager / member) added to the [Full-Stack FastAPI Template](https://github.com/fastapi/full-stack-fastapi-template). See the [Role-Based Access section](role-access-control/README.md#role-based-access-admin--manager--member). |
| [`ghost-tunnel-deploy/`](ghost-tunnel-deploy/) | One-command deployment of Ghost to Hetzner with no public SSH, only through a Cloudflare Tunnel. |
| [`ai-conversations/`](ai-conversations/) | Raw exports of the AI conversations for both tasks. |

## Time spent

1 h 38 min in total for both tasks (analysis, planning, implementation, review and
verification).

## Commit history

- The first commit imports the template unmodified (upstream commit noted in the
  message), so `git diff <first commit> -- role-access-control` shows exactly the task 1 changes.
- The next commits are task 1, then the task 2 commits under `ghost-tunnel-deploy/`.

The template's own GitHub workflows live under `role-access-control/.github/`
and do not run from this repository.
