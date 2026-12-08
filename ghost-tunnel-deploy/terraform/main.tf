terraform {
  required_version = ">= 1.6"
  required_providers {
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "1.71.0"
    }
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "5.30.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "3.9.1"
    }
  }
}

# Tokens come from HCLOUD_TOKEN and CLOUDFLARE_API_TOKEN in the environment.
provider "hcloud" {}
provider "cloudflare" {}

resource "random_password" "mysql_root" {
  length  = 32
  special = false
}

resource "random_password" "mysql_ghost" {
  length  = 32
  special = false
}

resource "random_bytes" "tunnel_secret" {
  length = 32
}

# --- Cloudflare: tunnel, DNS, Access on the SSH hostname ---

resource "cloudflare_zero_trust_tunnel_cloudflared" "ghost" {
  account_id    = var.cloudflare_account_id
  name          = var.name
  config_src    = "cloudflare"
  tunnel_secret = random_bytes.tunnel_secret.base64
}

data "cloudflare_zero_trust_tunnel_cloudflared_token" "ghost" {
  account_id = var.cloudflare_account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_cloudflared.ghost.id
}

resource "cloudflare_zero_trust_tunnel_cloudflared_config" "ghost" {
  account_id = var.cloudflare_account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_cloudflared.ghost.id
  config = {
    ingress = [
      { hostname = var.blog_hostname, service = "http://localhost:2368" },
      { hostname = var.ssh_hostname, service = "ssh://localhost:22" },
      { service = "http_status:404" },
    ]
  }
}

resource "cloudflare_dns_record" "blog" {
  zone_id = var.cloudflare_zone_id
  name    = var.blog_hostname
  type    = "CNAME"
  content = "${cloudflare_zero_trust_tunnel_cloudflared.ghost.id}.cfargotunnel.com"
  proxied = true
  ttl     = 1
}

resource "cloudflare_dns_record" "ssh" {
  zone_id = var.cloudflare_zone_id
  name    = var.ssh_hostname
  type    = "CNAME"
  content = "${cloudflare_zero_trust_tunnel_cloudflared.ghost.id}.cfargotunnel.com"
  proxied = true
  ttl     = 1
}

# Without this, anyone with cloudflared could reach sshd through the tunnel.
resource "cloudflare_zero_trust_access_policy" "ssh_admins" {
  account_id = var.cloudflare_account_id
  name       = "${var.name} SSH admins"
  decision   = "allow"
  include    = [for e in var.admin_emails : { email = { email = e } }]
}

resource "cloudflare_zero_trust_access_application" "ssh" {
  account_id       = var.cloudflare_account_id
  name             = "${var.name} SSH"
  type             = "self_hosted"
  domain           = var.ssh_hostname
  session_duration = "24h"
  policies = [
    { id = cloudflare_zero_trust_access_policy.ssh_admins.id, precedence = 1 },
  ]
}

# --- Hetzner: firewall with no inbound rules, VM configured by cloud-init ---

# No rules: all inbound traffic (IPv4 and IPv6, any port, ICMP) is dropped.
# Outbound stays open so the VM can pull images and dial out to Cloudflare.
resource "hcloud_firewall" "ghost" {
  name = var.name
}

# Registering a key also stops Hetzner from emailing a root password.
resource "hcloud_ssh_key" "admin" {
  name       = var.name
  public_key = var.ssh_public_key
}

resource "hcloud_server" "ghost" {
  name         = var.name
  server_type  = var.server_type
  location     = var.location
  image        = "ubuntu-24.04"
  ssh_keys     = [hcloud_ssh_key.admin.id]
  firewall_ids = [hcloud_firewall.ghost.id]

  public_net {
    ipv4_enabled = true
    ipv6_enabled = true
  }

  user_data = templatefile("${path.module}/cloud-init.yaml.tftpl", {
    ssh_public_key = var.ssh_public_key
    compose_b64    = filebase64("${path.module}/compose.yml")
    env_b64 = base64encode(join("\n", [
      "GHOST_URL=https://${var.blog_hostname}",
      "MYSQL_ROOT_PASSWORD=${random_password.mysql_root.result}",
      "MYSQL_PASSWORD=${random_password.mysql_ghost.result}",
      "TUNNEL_TOKEN=${data.cloudflare_zero_trust_tunnel_cloudflared_token.ghost.token}",
      "",
    ]))
  })

  # cloud-init only runs at first boot. Re-running deploy must not replace the
  # VM (that would delete the blog's data), so changes to these are ignored.
  lifecycle {
    ignore_changes = [user_data, ssh_keys, image]
  }

  depends_on = [cloudflare_zero_trust_tunnel_cloudflared_config.ghost]
}
