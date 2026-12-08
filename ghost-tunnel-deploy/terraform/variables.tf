variable "name" {
  description = "Name for the server, firewall, tunnel and Access objects."
  type        = string
  default     = "ghost"
}

variable "server_type" {
  type    = string
  default = "cx23"
}

variable "location" {
  type    = string
  default = "nbg1"
}

variable "cloudflare_account_id" {
  type = string
}

variable "cloudflare_zone_id" {
  type = string
}

variable "blog_hostname" {
  description = "Public blog hostname inside the Cloudflare zone, e.g. blog.example.com."
  type        = string
}

variable "ssh_hostname" {
  description = "SSH hostname inside the Cloudflare zone, protected by Cloudflare Access."
  type        = string
}

variable "admin_emails" {
  description = "Emails allowed through Cloudflare Access to the SSH hostname."
  type        = list(string)
  validation {
    condition     = length(var.admin_emails) > 0
    error_message = "At least one admin email is required."
  }
}

variable "ssh_public_key" {
  type = string
}
