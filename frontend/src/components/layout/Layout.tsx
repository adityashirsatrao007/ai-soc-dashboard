import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '@/context/AuthContext';
import { Shield, LayoutDashboard, AlertTriangle, FileText, LogOut, Wifi, WifiOff } from 'lucide-react';
import { useWebSocket } from '@/hooks';

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/alerts', icon: AlertTriangle, label: 'Alerts' },
  { to: '/logs', icon: FileText, label: 'Logs' },
];

export function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { connected } = useWebSocket('/ws/alerts');

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-64 bg-soc-card border-r border-soc-border flex flex-col">
        <div className="p-6 border-b border-soc-border">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-soc-accent/20 rounded-lg flex items-center justify-center">
              <Shield className="w-6 h-6 text-soc-accent" />
            </div>
            <div>
              <h1 className="font-bold text-lg">SOC AI</h1>
              <p className="text-xs text-gray-500">Security Center</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 p-4 space-y-1">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                  isActive
                    ? 'bg-soc-accent/10 text-soc-accent border border-soc-accent/20'
                    : 'text-gray-400 hover:text-gray-200 hover:bg-soc-bg/50'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span className="font-medium">{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-soc-border">
          <div className="flex items-center gap-2 mb-3 text-xs text-gray-500">
            {connected ? <Wifi className="w-3 h-3 text-green-400" /> : <WifiOff className="w-3 h-3 text-red-400" />}
            <span>{connected ? 'Live' : 'Disconnected'}</span>
          </div>
          <div className="flex items-center justify-between">
            <div className="text-sm">
              <p className="font-medium text-gray-200">{user?.username}</p>
              <p className="text-xs text-gray-500">{user?.user_type}</p>
            </div>
            <button onClick={handleLogout} className="p-2 text-gray-400 hover:text-red-400 transition-colors rounded-lg hover:bg-red-500/10">
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <div className="p-6">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
