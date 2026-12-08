# ghost-tunnel-deploy

One-command deployment of the [Ghost](https://ghost.org) blog platform to a cloud
provider, with no public SSH access: administration happens only through a tunnel.

## Task

> Develop one click script to deploy ghost blog platform at a cloud provider
> (AWS, GCP, Azure, Hetzner, etc) with no public SSH access, only through tunnels
> (any provider/app)

## Status

Approach under discussion. Nothing is implemented or deployed yet.

## Scope

In scope, because the task asks for it:

- One command deploys a VM with Ghost (production setup: MySQL 8) at a cloud provider.
- No public SSH: the firewall has no inbound rules (IPv4 and IPv6). The VM is
  configured with cloud-init, never over SSH.
- Admin access to the VM only through a tunnel. Blog visitors also reach Ghost
  through the tunnel, so no port is open.
- A teardown command.

Not set up, only noted here (not required by the task):

- Mail (SMTP). Without it Ghost cannot send staff invites, password resets or
  member sign-up emails.
- Backups of the database and content volume.
- Monitoring, log shipping, OS hardening beyond the closed firewall.
- Restricting `/ghost` (the admin panel). On a fresh install the first visitor
  to `/ghost/#/setup` can create the owner account, so finish setup right after
  deploying.
- The cloud provider's web console stays available as an emergency path; it is
  not SSH.

## Prerequisites

TBD

## Deploy

TBD

## Access (admin, through the tunnel)

TBD

## Teardown

TBD

## What was and was not verified

TBD

## AI conversations

Raw exports of the AI coding conversations used for this task go in `ai-conversations/`.
