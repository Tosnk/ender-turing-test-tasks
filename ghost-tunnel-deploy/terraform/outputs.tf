output "blog_url" {
  value = "https://${var.blog_hostname}"
}

output "ssh_hostname" {
  value = var.ssh_hostname
}

output "server_ipv4" {
  description = "Public IPv4 (all inbound blocked; used only for the nmap check)."
  value       = hcloud_server.ghost.ipv4_address
}

output "server_ipv6" {
  value = hcloud_server.ghost.ipv6_address
}
