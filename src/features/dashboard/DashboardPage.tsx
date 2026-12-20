import { useQuery } from '@tanstack/react-query'
import { queryKeys } from '@/lib/query-keys'
import { formatCompact } from '@/lib/format'
import { PageHeader } from '@/components/layout/PageHeader'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/Card'
import { ErrorState } from '@/components/ui/Feedback'
import { Skeleton } from '@/components/ui/Skeleton'
import { AreaChart } from '@/components/charts/AreaChart'
import { DonutChart } from '@/components/charts/DonutChart'
import { KpiCard, KpiCardSkeleton } from './components/KpiCard'
import { ActivityFeed } from './components/ActivityFeed'
import { dashboardService } from './dashboard.service'

const SOURCE_COLORS = ['var(--chart-1)', 'var(--chart-2)', 'var(--chart-3)', 'var(--chart-4)', 'var(--primary)']

export function DashboardPage() {
  const overview = useQuery({
    queryKey: queryKeys.dashboard.overview,
    queryFn: dashboardService.getOverview,
  })
  const activity = useQuery({
    queryKey: queryKeys.dashboard.activity,
    queryFn: () => dashboardService.getActivity(6),
  })

  const sources = overview.data?.trafficSources ?? []
  const sourceTotal = sources.reduce((sum, item) => sum + item.visits, 0)
  const segments = sources.map((item, index) => ({
    label: item.source,
    value: item.visits,
    color: SOURCE_COLORS[index % SOURCE_COLORS.length],
  }))

  return (
    <>
      <PageHeader
        title="Overview"
        description="A clear view of your business performance and recent activity."
      />
      <div className="page-section business-dashboard">
        {overview.isError ? (
          <ErrorState message="Dashboard metrics could not be loaded." onRetry={() => overview.refetch()} />
        ) : (
          <section className="business-dashboard__metrics" aria-label="Key performance indicators">
            {overview.isPending
              ? [0, 1, 2].map((item) => <KpiCardSkeleton key={item} />)
              : overview.data.kpis.slice(0, 3).map((kpi) => <KpiCard key={kpi.id} kpi={kpi} />)}
          </section>
        )}

        <section className="business-dashboard__primary">
          <Card className="business-dashboard__revenue">
            <CardHeader>
              <div>
                <CardTitle>Revenue overview</CardTitle>
                <CardDescription>Performance across the last 12 months</CardDescription>
              </div>
              <span className="business-dashboard__period">Last 12 months</span>
            </CardHeader>
            <CardContent>
              {overview.isPending ? (
                <Skeleton style={{ height: 250 }} />
              ) : overview.isError ? (
                <ErrorState compact message="Revenue data is unavailable." />
              ) : (
                <AreaChart
                  data={overview.data.revenueByMonth}
                  height={260}
                  formatValue={(value) => formatCompact(value)}
                  ariaLabel="Revenue over the last 12 months"
                />
              )}
            </CardContent>
          </Card>

          <Card className="business-dashboard__sources">
            <CardHeader>
              <div>
                <CardTitle>Traffic sources</CardTitle>
                <CardDescription>Attribution from connected website analytics</CardDescription>
              </div>
            </CardHeader>
            <CardContent>
              {overview.isPending ? (
                <Skeleton style={{ height: 210 }} />
              ) : overview.isError ? (
                <ErrorState compact message="Traffic data is unavailable." />
              ) : sources.length ? (
                <div className="business-dashboard__source-content">
                  <div className="business-dashboard__donut">
                    <DonutChart segments={segments} size={154} thickness={18} ariaLabel="Traffic sources distribution" />
                    <div className="business-dashboard__donut-center">
                      <strong>{formatCompact(sourceTotal)}</strong>
                      <span>Visits</span>
                    </div>
                  </div>
                  <ul className="business-dashboard__source-list">
                    {sources.map((source, index) => (
                      <li key={source.source}>
                        <span className="business-dashboard__source-name">
                          <i style={{ background: SOURCE_COLORS[index % SOURCE_COLORS.length] }} />
                          {source.source}
                        </span>
                        <strong>{source.share}%</strong>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : (
                <div className="business-dashboard__empty">
                  <span className="business-dashboard__empty-mark">↗</span>
                  <strong>Attribution is not connected yet</strong>
                  <p>Traffic insights will appear here when a website analytics source is connected.</p>
                </div>
              )}
            </CardContent>
          </Card>
        </section>

        <Card className="business-dashboard__activity">
          <CardHeader>
            <div>
              <CardTitle>Recent activity</CardTitle>
              <CardDescription>Latest updates across your workspace</CardDescription>
            </div>
            <span className="business-dashboard__live"><i /> Activity feed</span>
          </CardHeader>
          <CardContent>
            {activity.isError ? (
              <ErrorState compact message="Recent activity could not be loaded." onRetry={() => activity.refetch()} />
            ) : (
              <ActivityFeed events={activity.data} />
            )}
          </CardContent>
        </Card>
      </div>
    </>
  )
}
