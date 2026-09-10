import { useState } from 'react';
import { useAlerts } from '@/hooks';
import { api } from '@/utils/api';
import { formatDistanceToNow } from 'date-fns';
import { Search, Filter, RefreshCw } from 'lucide-react';
import clsx from 'clsx';

const severityConfig: Record<string, { bg: string; text: string; border: string }> = {
  critical: { bg: 'bg-red-500/10', text: 'text-red-400', border: 'border-red-500/20' },
  high: { bg: 'bg-orange-500/10', text: 'text-orange-400', border: 'border-orange-500/20' },
  medium: { bg: 'bg-yellow-500/10', text: 'text-yellow-400', border: 'border-yellow-500/20' },
  low: { bg: 'bg-green-500/10', text: 'text-green-400', border: 'border-green-500/20' },
  info: { bg: 'bg-cyan-500/10', text: 'text-cyan-400', border: 'border-cyan-500/20' },
};

const statusColors: Record<string, string> = {
  open: 'bg-red-500/20 text-red-400',
  investigating: 'bg-yellow-500/20 text-yellow-400',
  resolved: 'bg-green-500/20 text-green-400',
  false_positive: 'bg-gray-500/20 text-gray-400',
};

export function AlertsPage() {
  const [severityFilter, setSeverityFilter] = useState<string | undefined>();
  const [statusFilter, setStatusFilter] = useState<string | undefined>();
  const { alerts, loading, refetch } = useAlerts({ severity: severityFilter, status: statusFilter });
  const [expandedId, setExpandedId] = useState<number | null>(null);

  const handleStatusChange = async (alertId: number, newStatus: string) => {
    try {
      await api.updateAlert(alertId, { status: newStatus });
      refetch();
    } catch (err) {
      console.error('Failed to update alert:', err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Alerts</h1>
          <p className="text-gray-500 text-sm">Security alerts requiring attention</p>
        </div>
        <button onClick={() => refetch()} className="btn-secondary flex items-center gap-2">
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-gray-500" />
          <span className="text-sm text-gray-400">Severity:</span>
          {['critical', 'high', 'medium', 'low', 'info'].map((s) => (
            <button
              key={s}
              onClick={() => setSeverityFilter(severityFilter === s ? undefined : s)}
              className={clsx(
                'px-3 py-1 rounded-full text-xs font-medium transition-colors capitalize',
                severityFilter === s
                  ? 'bg-soc-accent text-white'
                  : 'bg-soc-bg text-gray-400 hover:text-gray-200'
              )}
            >
              {s}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-400">Status:</span>
          {['open', 'investigating', 'resolved', 'false_positive'].map((s) => (
            <button
              key={s}
              onClick={() => setStatusFilter(statusFilter === s ? undefined : s)}
              className={clsx(
                'px-3 py-1 rounded-full text-xs font-medium transition-colors',
                statusFilter === s
                  ? 'bg-soc-accent text-white'
                  : 'bg-soc-bg text-gray-400 hover:text-gray-200'
              )}
            >
              {s.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {/* Alerts List */}
      {loading ? (
        <div className="flex items-center justify-center h-40">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-soc-accent"></div>
        </div>
      ) : alerts.length === 0 ? (
        <div className="card text-center py-12 text-gray-500">
          <Search className="w-12 h-12 mx-auto mb-4 opacity-50" />
          <p>No alerts match your filters</p>
        </div>
      ) : (
        <div className="space-y-3">
          {alerts.map((alert) => {
            const colors = severityConfig[alert.severity] || severityConfig.info;
            const isExpanded = expandedId === alert.id;

            return (
              <div
                key={alert.id}
                className={clsx('card-hover cursor-pointer', colors.border)}
                onClick={() => setExpandedId(isExpanded ? null : alert.id)}
              >
                <div className="flex items-start gap-4">
                  <div className={clsx('w-3 h-3 rounded-full mt-1.5 shrink-0', colors.bg.replace('/10', ''), alert.severity === 'critical' && 'animate-pulse')}></div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <h3 className="font-semibold">{alert.title}</h3>
                      <span className={clsx('px-2 py-0.5 rounded text-xs font-medium', `badge-${alert.severity}`)}>
                        {alert.severity}
                      </span>
                      <span className={clsx('px-2 py-0.5 rounded text-xs', statusColors[alert.status])}>
                        {alert.status.replace('_', ' ')}
                      </span>
                    </div>
                    <p className="text-sm text-gray-400 mb-2">{alert.description}</p>
                    <div className="flex items-center gap-4 text-xs text-gray-500">
                      <span>Source: {alert.source_ip || 'Unknown'}</span>
                      {alert.source_country && <span>Country: {alert.source_country}</span>}
                      <span>Type: {alert.threat_type.replace(/_/g, ' ')}</span>
                      <span>Score: {(alert.risk_score * 100).toFixed(0)}%</span>
                      <span>{formatDistanceToNow(new Date(alert.created_at), { addSuffix: true })}</span>
                    </div>
                  </div>
                </div>

                {isExpanded && (
                  <div className="mt-4 pt-4 border-t border-soc-border space-y-3">
                    {alert.evidence && (
                      <div>
                        <p className="text-xs text-gray-400 mb-1">Evidence</p>
                        <p className="text-sm bg-soc-bg rounded-lg p-3 font-mono">{alert.evidence}</p>
                      </div>
                    )}
                    {alert.recommendation && (
                      <div>
                        <p className="text-xs text-gray-400 mb-1">AI Recommendation</p>
                        <p className="text-sm bg-soc-accent/5 border border-soc-accent/20 rounded-lg p-3">{alert.recommendation}</p>
                      </div>
                    )}
                    <div className="flex gap-2 pt-2">
                      {alert.status === 'open' && (
                        <button
                          onClick={(e) => { e.stopPropagation(); handleStatusChange(alert.id, 'investigating'); }}
                          className="btn-secondary text-xs"
                        >
                          Start Investigation
                        </button>
                      )}
                      {alert.status !== 'resolved' && (
                        <button
                          onClick={(e) => { e.stopPropagation(); handleStatusChange(alert.id, 'resolved'); }}
                          className="btn-primary text-xs"
                        >
                          Mark Resolved
                        </button>
                      )}
                      <button
                        onClick={(e) => { e.stopPropagation(); handleStatusChange(alert.id, 'false_positive'); }}
                        className="btn-secondary text-xs text-gray-500"
                      >
                        False Positive
                      </button>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
