import type { CSSProperties } from 'react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, CartesianGrid,
} from 'recharts';

type BarStyle = { isDark: boolean; primary: string; tooltipStyle: CSSProperties };
export type OwnerChartProps =
  | ({ kind: 'week'; data: { day: string; revenue: number; expenses: number }[] } & BarStyle)
  | ({ kind: 'services'; data: { name: string; revenue: number }[] } & BarStyle)
  | { kind: 'status'; data: { name: string; value: number; color: string }[] }
  | {
      kind: 'referrals';
      data: { label: string; count: number; revenue: number }[];
      palette: string[];
      tooltipStyle: CSSProperties;
    };

export default function OwnerChart(props: OwnerChartProps) {
  if (props.kind === 'status') {
    return (
      <PieChart width={80} height={80}>
        <Pie data={props.data} cx={35} cy={35} innerRadius={22} outerRadius={36} dataKey="value" strokeWidth={0}>
          {props.data.map(entry => <Cell key={entry.name} fill={entry.color} />)}
        </Pie>
      </PieChart>
    );
  }
  if (props.kind === 'referrals') {
    const { data, palette, tooltipStyle } = props;
    return (
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie data={data} dataKey="count" nameKey="label" innerRadius={36} outerRadius={62} paddingAngle={2} strokeWidth={0}>
            {data.map((entry, idx) => <Cell key={entry.label} fill={palette[idx % palette.length]} />)}
          </Pie>
          <Tooltip contentStyle={tooltipStyle} formatter={(v, _n, p) => [`${v} зап. · ${p.payload.revenue.toLocaleString('ru')} ₽`, p.payload.label]} />
        </PieChart>
      </ResponsiveContainer>
    );
  }
  const { data, isDark, primary, tooltipStyle } = props;
  const weekly = props.kind === 'week';
  const tickColor = isDark ? '#A1A1AA' : '#71717A';
  const radius = weekly ? 3 : 4;
  return (
    <ResponsiveContainer width="100%" height={120}>
      <BarChart data={data} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke={isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)'} />
        <XAxis dataKey={weekly ? 'day' : 'name'} tick={{ fontSize: 9, fill: tickColor }} axisLine={false} tickLine={false} />
        <YAxis tick={{ fontSize: 8, fill: tickColor }} axisLine={false} tickLine={false} />
        <Tooltip contentStyle={tooltipStyle} />
        <Bar dataKey="revenue" fill={primary} radius={[radius, radius, 0, 0]} name="Выручка" />
        {weekly && <Bar dataKey="expenses" fill="#FF6B6B" radius={[3, 3, 0, 0]} name="Расходы" />}
      </BarChart>
    </ResponsiveContainer>
  );
}
