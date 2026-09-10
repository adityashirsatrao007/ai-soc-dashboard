import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface Props {
  data: Array<{ type: string; count: number }>;
}

export function ThreatBarChart({ data }: Props) {
  if (!data || data.length === 0) {
    return <div className="h-64 flex items-center justify-center text-gray-500">No threat data</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} layout="vertical">
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
        <XAxis type="number" stroke="#6b7280" fontSize={11} />
        <YAxis
          type="category"
          dataKey="type"
          stroke="#6b7280"
          fontSize={11}
          width={130}
          tickFormatter={(v) => v.replace(/_/g, ' ')}
        />
        <Tooltip
          contentStyle={{ backgroundColor: '#111827', border: '1px solid #1f2937', borderRadius: '8px' }}
          formatter={(value: number) => [`${value} alerts`, 'Count']}
          labelFormatter={(label) => String(label).replace(/_/g, ' ')}
        />
        <Bar dataKey="count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
