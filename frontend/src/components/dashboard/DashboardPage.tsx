import { useDashboard } from '@/hooks';
import { StatCard } from './StatCard';
import { AlertTrendChart } from '@/components/charts/AlertTrendChart';
import { SeverityPieChart } from '@/components/charts/SeverityPieChart';
import { ThreatBarChart } from '@/components/charts/ThreatBarChart';
import { WorldMap } from '@/components/charts/WorldMap';
import { RecentAlerts } from './RecentAlerts';
import { ThreatIntelPanel } from './ThreatIntelPanel';
import { Shield, AlertTriangle, AlertOctagon, Activity, Eye, CheckCircle } from 'lucide-react';

export function DashboardPage() {
  const { stats, loading } = useDashboard();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-soc-accent mx-auto mb-4"></div>
          <p className="text-gray-500">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (!stats) {
    return <div className="text-center text-gray-500 py-20">Failed to load dashboard data</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Security Dashboard</h1>
          <p className="text-gray-500 text-sm">Real-time threat monitoring and analysis</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
          <span className="text-sm text-gray-400">Live</span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <StatCard
          label="Total Alerts"
          value={stats.total_alerts}
          icon={Shield}
          color="text-soc-accent"
          bgColor="bg-soc-accent/10"
        />
        <StatCard
          label="Critical"
          value={stats.critical_alerts}
          icon={AlertOctagon}
          color="text-soc-critical"
          bgColor="bg-soc-critical/10"
          pulse
        />
        <StatCard
          label="High"
          value={stats.high_alerts}
          icon={AlertTriangle}
          color="text-soc-high"
          bgColor="bg-soc-high/10"
        />
        <StatCard
          label="Open"
          value={stats.open_alerts}
          icon={Eye}
          color="text-yellow-400"
          bgColor="bg-yellow-400/10"
        />
        <StatCard
          label="Investigating"
          value={stats.investigating_alerts}
          icon={Activity}
          color="text-purple-400"
          bgColor="bg-purple-400/10"
        />
        <StatCard
          label="Resolved"
          value={stats.resolved_alerts}
          icon={CheckCircle}
          color="text-green-400"
          bgColor="bg-green-400/10"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Alert Trend (30 Days)</h3>
          <AlertTrendChart data={stats.alerts_trend} />
        </div>
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Severity Distribution</h3>
          <SeverityPieChart data={stats.severity_distribution} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Top Threat Types</h3>
          <ThreatBarChart data={stats.top_threat_types} />
        </div>
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Attack Origins</h3>
          <WorldMap data={stats.top_source_countries} />
        </div>
      </div>

      {/* Threat Intelligence Panel */}
      <ThreatIntelPanel />

      {/* Recent Alerts */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Recent Critical Alerts</h3>
        <RecentAlerts />
      </div>
    </div>
  );
}
