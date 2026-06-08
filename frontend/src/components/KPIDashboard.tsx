import { useEffect, useState } from "react";
import {
  LineChart, Line, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from "recharts";
import { fetchKPIs } from "@/hooks/useDispatch";
import { TrendingUp, Clock, Shield, AlertTriangle, Users, Briefcase } from "lucide-react";

interface KPIData {
  jobs_dispatched_today: number;
  avg_dispatch_time_seconds: number;
  sla_compliance_rate: number;
  escalation_rate: number;
  technician_utilization_rate: number;
  open_jobs: number;
  assigned_jobs: number;
  trend: { date: string; jobs: number; sla_rate: number }[];
}

function MetricCard({
  label, value, icon: Icon, color, subtitle,
}: {
  label: string; value: string; icon: React.ElementType; color: string; subtitle?: string;
}) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
      <div className="flex items-start justify-between mb-2">
        <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">{label}</p>
        <div className={`w-8 h-8 rounded-lg ${color} flex items-center justify-center`}>
          <Icon size={16} className="text-white" />
        </div>
      </div>
      <p className="text-2xl font-semibold text-gray-900">{value}</p>
      {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
    </div>
  );
}

export default function KPIDashboard() {
  const [data, setData] = useState<KPIData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchKPIs()
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));

    const interval = setInterval(() => {
      fetchKPIs().then(setData).catch(console.error);
    }, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400">
        Loading metrics...
      </div>
    );
  }

  if (!data) return <div className="text-red-500 p-4">Failed to load metrics. Is the backend running?</div>;

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <MetricCard
          label="Dispatched Today"
          value={String(data.jobs_dispatched_today)}
          icon={Briefcase}
          color="bg-blue-500"
          subtitle="jobs assigned"
        />
        <MetricCard
          label="Avg Decision Time"
          value={`${data.avg_dispatch_time_seconds}s`}
          icon={Clock}
          color="bg-purple-500"
          subtitle="agent response"
        />
        <MetricCard
          label="SLA Compliance"
          value={`${Math.round(data.sla_compliance_rate * 100)}%`}
          icon={Shield}
          color={data.sla_compliance_rate >= 0.9 ? "bg-green-500" : "bg-orange-500"}
          subtitle="within deadline"
        />
        <MetricCard
          label="Escalation Rate"
          value={`${Math.round(data.escalation_rate * 100)}%`}
          icon={AlertTriangle}
          color={data.escalation_rate <= 0.1 ? "bg-green-500" : "bg-red-500"}
          subtitle="needs human review"
        />
        <MetricCard
          label="Tech Utilization"
          value={`${Math.round(data.technician_utilization_rate * 100)}%`}
          icon={Users}
          color="bg-teal-500"
          subtitle="currently on jobs"
        />
        <MetricCard
          label="Open Jobs"
          value={`${data.open_jobs}`}
          icon={TrendingUp}
          color="bg-amber-500"
          subtitle={`${data.assigned_jobs} assigned`}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
          <h3 className="text-sm font-medium text-gray-700 mb-4">Jobs dispatched — last 7 days</h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={data.trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="jobs" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
          <h3 className="text-sm font-medium text-gray-700 mb-4">SLA compliance — last 7 days</h3>
          <ResponsiveContainer width="100%" height={180}>
            <LineChart data={data.trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis domain={[0, 1]} tickFormatter={(v) => `${Math.round(v * 100)}%`} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v: number) => `${Math.round(v * 100)}%`} />
              <Line type="monotone" dataKey="sla_rate" stroke="#10b981" strokeWidth={2} dot={{ r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
