# ghost-tunnel-deploy

One-command deployment of the [Ghost](https://ghost.org) blog platform to a cloud
provider, with no public SSH access: administration happens only through a tunnel.

## Task

> Develop one click script to deploy ghost blog platform at a cloud provider
> (AWS, GCP, Azure, Hetzner, etc) with no public SSH access, only through tunnels
> (any provider/app)

## Scope

In scope, because the task asks for it:

- One command deploys a Hetzner VM with Ghost 6 (MySQL 8.4, as Ghost requires in production).
- No public SSH: the Hetzner firewall has no inbound rules, so every inbound
  packet (IPv4 and IPv6, any port) is dropped. The VM is configured by cloud-init
  at first boot, never over SSH.
- A Cloudflare Tunnel (outbound from the VM) serves two hostnames: the public
  blog, and SSH. The SSH hostname is behind a Cloudflare Access policy for the
  admin emails; without it anyone with `cloudflared` could reach sshd.
- A teardown command.

Not set up, only noted here (not required by the task):

- Mail (SMTP). Ghost cannot send staff invites, password resets or member
  sign-up emails. Because of that, Ghost's staff device verification (an email
  code on each new-device login, on by default in Ghost 6) is turned off,
  otherwise the admin could not log in again.
- Backups, monitoring, OS hardening beyond the closed firewall.
- Restricting `/ghost`. On a fresh install the first visitor to `/ghost/` can
  create the owner account, so create it right after deploying.
- Ghost 6's ActivityPub/social web service (it logs an error at boot without it).
- The Hetzner web console stays available as an emergency path; it is not SSH.

## Prerequisites

- Docker and curl on your machine. Terraform runs in a container.
- A Hetzner Cloud project and API token.
- A domain on Cloudflare, with Zero Trust enabled on the account (the free plan
  is enough). The API token needs Account: Cloudflare Tunnel Edit,
  Account: Access: Apps and Policies Edit, Zone: DNS Edit.
- An SSH key pair, and `cloudflared` on your machine to SSH in.

## Deploy

```bash
cp .env.example .env   # fill it in
./deploy.sh
```

`deploy.sh` checks the prerequisites and `.env`, runs `terraform apply`, prints
the server's IPs and waits until the blog answers. Re-running it is safe: with
unchanged inputs Terraform changes nothing, and it never replaces the VM
(`user_data` changes are ignored, because a new VM would lose the blog's data).
If a run fails halfway, run it again; Terraform continues from its state.

The flip side: edits to `terraform/compose.yml` or `cloud-init.yaml.tftpl` (for
example a new Ghost image version) do not reach an existing VM on re-run. Apply
them on the VM through the SSH tunnel (`/opt/ghost`), or destroy and deploy again.

Terraform state, which holds the generated MySQL passwords and tunnel secret,
stays in `terraform/` on your machine and is gitignored. The same secrets are
also in the VM's `user_data`, which Hetzner keeps: anyone with access to the
Hetzner project, or with a shell on the VM (metadata service), can read them.

## Access (admin, through the tunnel)

```bash
ssh -o ProxyCommand="cloudflared access ssh --hostname %h" ops@ssh.example.com
```

Cloudflare Access opens a browser login (one-time code to an allowed email).

## Check that nothing is open

Use the IPs that `deploy.sh` prints:

```bash
nmap -Pn -p 22,80,443,2368,3306 <server_ipv4>      # all "filtered"
nmap -6 -Pn -p 22,80,443,2368,3306 <server_ipv6>   # all "filtered"
ssh -o ConnectTimeout=10 ops@<server_ipv4>         # times out
```

## Teardown

```bash
./destroy.sh
```

Deletes the VM, its data, the firewall, the tunnel, the DNS records and the
Access app. Terraform asks for confirmation.

## What was and was not verified

Verified locally, without cloud credentials:

- `terraform fmt -check` and `terraform validate` (Terraform 1.17.3 in Docker,
  providers hcloud 1.71.0, cloudflare 5.30.0, random 3.9.1).
- The rendered cloud-init passes `cloud-init schema` (cloud-init 26.2 in an
  Ubuntu 24.04 container), and `docker.io` and `docker-compose-v2` are
  installable there.
- `shellcheck` (v0.11.0 in Docker) on all scripts.
- With a fake `.env`: missing or empty values stop the script with a message,
  and values reach Terraform (checked with `terraform console`).
- `terraform/compose.yml` starts Ghost and MySQL in local Docker: the site
  answers 200, plain HTTP redirects to the `https://` URL, owner setup works, and
  a login from a new session is accepted. With Ghost's default
  (verification on) the same login is not.

Not verified (needs real accounts and money): an actual deploy on Hetzner and
Cloudflare, the `cx23` server type in `nbg1`, the exact API token permissions,
the tunnel, Cloudflare Access on SSH, and the closed ports from outside.

Time spent: 1 h 38 min in total for both tasks (analysis, planning, implementation, review and verification).

## AI conversations

Raw exports of the AI coding conversations are in [`ai-conversations/`](../ai-conversations/) at the repository root.
