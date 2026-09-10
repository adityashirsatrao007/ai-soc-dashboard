import { useLogs } from '@/hooks';
import clsx from 'clsx';

const severityColors: Record<string, string> = {
  critical: 'text-red-400',
  high: 'text-orange-400',
  medium: 'text-yellow-400',
  low: 'text-green-400',
  info: 'text-cyan-400',
};

export function LogsPage() {
  const { logs, loading } = useLogs();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-soc-accent"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Log Stream</h1>
        <p className="text-gray-500 text-sm">Real-time security log monitoring</p>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-soc-border">
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Time</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Source IP</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Event</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Message</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Severity</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Score</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr
                  key={log.id}
                  className={clsx(
                    'border-b border-soc-border/50 hover:bg-soc-bg/50 transition-colors',
                    log.is_suspicious && 'bg-red-500/5'
                  )}
                >
                  <td className="py-3 px-4 text-gray-400 whitespace-nowrap">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </td>
                  <td className="py-3 px-4 font-mono text-xs">{log.source_ip}</td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-1 rounded text-xs bg-soc-accent/10 text-soc-accent">
                      {log.event_type}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-gray-300 max-w-md truncate">{log.message}</td>
                  <td className={clsx('py-3 px-4 font-medium', severityColors[log.severity])}>
                    {log.severity}
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2">
                      <div className="w-16 h-1.5 bg-soc-bg rounded-full overflow-hidden">
                        <div
                          className={clsx(
                            'h-full rounded-full',
                            log.threat_score >= 0.8 ? 'bg-red-500' :
                            log.threat_score >= 0.5 ? 'bg-orange-500' :
                            log.threat_score >= 0.3 ? 'bg-yellow-500' : 'bg-green-500'
                          )}
                          style={{ width: `${log.threat_score * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-xs text-gray-500">{(log.threat_score * 100).toFixed(0)}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
