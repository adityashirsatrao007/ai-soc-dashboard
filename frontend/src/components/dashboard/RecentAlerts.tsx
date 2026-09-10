import { useAlerts } from '@/hooks';
import { formatDistanceToNow } from 'date-fns';
import { useNavigate } from 'react-router-dom';

const severityColors: Record<string, string> = {
  critical: 'bg-red-500',
  high: 'bg-orange-500',
  medium: 'bg-yellow-500',
  low: 'bg-green-500',
  info: 'bg-cyan-500',
};

export function RecentAlerts() {
  const { alerts, loading } = useAlerts({ severity: 'critical' });
  const navigate = useNavigate();

  if (loading) {
    return <div className="text-center py-8 text-gray-500">Loading alerts...</div>;
  }

  return (
    <div className="space-y-3 max-h-80 overflow-auto">
      {alerts.length === 0 ? (
        <p className="text-gray-500 text-center py-8">No critical alerts</p>
      ) : (
        alerts.slice(0, 10).map((alert) => (
          <div
            key={alert.id}
            onClick={() => navigate('/alerts')}
            className="flex items-center gap-4 p-3 rounded-lg bg-soc-bg/50 hover:bg-soc-bg cursor-pointer transition-colors"
          >
            <div className={`w-2 h-2 rounded-full ${severityColors[alert.severity]} animate-pulse`}></div>
            <div className="flex-1 min-w-0">
              <p className="font-medium text-sm truncate">{alert.title}</p>
              <p className="text-xs text-gray-500 truncate">{alert.description}</p>
            </div>
            <div className="text-right shrink-0">
              <p className="text-xs text-gray-400">{alert.source_ip}</p>
              <p className="text-xs text-gray-600">
                {formatDistanceToNow(new Date(alert.created_at), { addSuffix: true })}
              </p>
            </div>
          </div>
        ))
      )}
    </div>
  );
}
