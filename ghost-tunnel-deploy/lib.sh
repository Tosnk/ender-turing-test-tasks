# shellcheck shell=bash
# Shared by deploy.sh and destroy.sh: checks prerequisites, loads .env and
# runs Terraform in Docker so nothing has to be installed on the host.
set -euo pipefail

TF_IMAGE="hashicorp/terraform:1.17.3"
cd "$(dirname "${BASH_SOURCE[0]}")"

die() { echo "error: $*" >&2; exit 1; }

for c in docker curl; do command -v "$c" >/dev/null 2>&1 || die "$c is required"; done
docker info >/dev/null 2>&1 || die "the docker daemon is not running"
[ -f .env ] || die ".env not found: run 'cp .env.example .env' and fill it in"

# Read KEY=VALUE lines without executing .env as shell code.
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in '' | '#'*) continue ;; esac
  key="${line%%=*}"
  val="${line#*=}"
  [[ "$key" =~ ^[A-Z_][A-Z0-9_]*$ ]] || die "bad line in .env: $line"
  val="${val%\"}"; val="${val#\"}"
  export "$key=$val"
done < .env

for v in HCLOUD_TOKEN CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID CLOUDFLARE_ZONE_ID \
         BLOG_HOSTNAME SSH_HOSTNAME ADMIN_EMAILS SSH_PUBLIC_KEY_FILE; do
  [ -n "${!v:-}" ] || die "$v is empty in .env"
done

key_file="${SSH_PUBLIC_KEY_FILE/#\~/$HOME}"
[ -f "$key_file" ] || die "SSH public key not found: $key_file"

# "a@x.com, b@y.com" -> ["a@x.com","b@y.com"]
emails_hcl="[$(printf '%s' "$ADMIN_EMAILS" | tr -d ' ' | tr ',' '\n' | sed '/^$/d; s/.*/"&"/' | paste -sd, -)]"

export TF_VAR_cloudflare_account_id="$CLOUDFLARE_ACCOUNT_ID"
export TF_VAR_cloudflare_zone_id="$CLOUDFLARE_ZONE_ID"
export TF_VAR_blog_hostname="$BLOG_HOSTNAME"
export TF_VAR_ssh_hostname="$SSH_HOSTNAME"
export TF_VAR_admin_emails="$emails_hcl"
TF_VAR_ssh_public_key="$(cat "$key_file")"
export TF_VAR_ssh_public_key
[ -z "${SERVER_TYPE:-}" ] || export TF_VAR_server_type="$SERVER_TYPE"
[ -z "${LOCATION:-}" ] || export TF_VAR_location="$LOCATION"

# State (which holds the generated secrets) stays in ./terraform, gitignored.
tf() {
  local args=(--rm -v "$PWD/terraform:/work" -w /work
              --user "$(id -u):$(id -g)" -e HOME=/tmp
              -e HCLOUD_TOKEN -e CLOUDFLARE_API_TOKEN)
  local v
  for v in $(compgen -e | grep '^TF_VAR_'); do args+=(-e "$v"); done
  if [ -t 0 ]; then args+=(-it); else args+=(-i); fi
  docker run "${args[@]}" "$TF_IMAGE" "$@"
}
