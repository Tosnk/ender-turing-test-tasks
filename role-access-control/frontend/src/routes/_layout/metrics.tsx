import { useQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"

import { MetricsService, UsersService } from "@/client"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { can, ROLE_LABELS, ROLES } from "@/lib/permissions"

export const Route = createFileRoute("/_layout/metrics")({
  component: Metrics,
  beforeLoad: async () => {
    const { data: user } = await UsersService.readUserMe()
    if (!can(user, "metrics:read")) {
      throw redirect({
        to: "/",
      })
    }
  },
  head: () => ({
    meta: [
      {
        title: "Metrics - FastAPI Template",
      },
    ],
  }),
})

function StatCard({ title, value }: { title: string; value?: number }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-2xl font-bold">{value ?? "-"}</p>
      </CardContent>
    </Card>
  )
}

function Metrics() {
  const { data: metrics } = useQuery({
    queryKey: ["metrics"],
    queryFn: async () => (await MetricsService.readMetrics()).data,
  })

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Metrics</h1>
        <p className="text-muted-foreground">User counts by role and status</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard title="Total users" value={metrics?.total} />
        <StatCard title="Active" value={metrics?.active} />
        <StatCard title="Inactive" value={metrics?.inactive} />
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        {ROLES.map((role) => (
          <StatCard
            key={role}
            title={ROLE_LABELS[role]}
            value={metrics ? (metrics.by_role[role] ?? 0) : undefined}
          />
        ))}
      </div>
    </div>
  )
}
