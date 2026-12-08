#!/usr/bin/env bash
# Creates or updates the deployment. Safe to re-run: Terraform only applies
# what changed, and the VM itself is never replaced by a re-run.
set -euo pipefail
# shellcheck source=lib.sh
. "$(dirname "$0")/lib.sh"

tf init -input=false
tf apply -input=false -auto-approve
tf output

blog_url="https://$BLOG_HOSTNAME"
echo "Waiting for $blog_url (first boot installs Docker and starts Ghost; a few minutes)..."
for _ in $(seq 1 60); do
  if [ "$(curl -s -o /dev/null -w '%{http_code}' "$blog_url/")" = "200" ]; then
    cat <<MSG

Ghost is up: $blog_url
Create the owner account now: $blog_url/ghost/
  (until you do, anyone who opens that page can create it)

Admin SSH, only through the tunnel and Cloudflare Access (needs cloudflared locally):
  ssh -o ProxyCommand="cloudflared access ssh --hostname %h" ops@$SSH_HOSTNAME
MSG
    exit 0
  fi
  sleep 10
done
die "$blog_url did not answer 200 within 10 minutes; re-run ./deploy.sh or check the VM through SSH"
