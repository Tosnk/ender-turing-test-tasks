import type { Role, UserPublic } from "@/client"

// The backend is the only place that maps roles to permissions; the UI only reads
// the `permissions` list the API returns for the current user.
export type Permission =
  | "users:read"
  | "users:manage"
  | "metrics:read"
  | "items:manage_all"
  | "admin:utils"

export function can(
  user: UserPublic | null | undefined,
  permission: Permission,
): boolean {
  return user?.permissions.includes(permission) ?? false
}

export const ROLE_LABELS: Record<Role, string> = {
  admin: "Admin",
  manager: "Manager",
  member: "Member",
}

export const ROLES: Role[] = ["admin", "manager", "member"]
