import { LucideIcon } from 'lucide-react';
import clsx from 'clsx';

interface StatCardProps {
  label: string;
  value: number;
  icon: LucideIcon;
  color: string;
  bgColor: string;
  pulse?: boolean;
}

export function StatCard({ label, value, icon: Icon, color, bgColor, pulse }: StatCardProps) {
  return (
    <div className={clsx('stat-card', pulse && 'alert-pulse')}>
      <div className={clsx('w-10 h-10 rounded-lg flex items-center justify-center mb-3', bgColor)}>
        <Icon className={clsx('w-5 h-5', color)} />
      </div>
      <p className="text-2xl font-bold">{value.toLocaleString()}</p>
      <p className="text-xs text-gray-500 mt-1">{label}</p>
    </div>
  );
}
