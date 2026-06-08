import { useEffect, useState } from "react";
import { fetchJobs } from "@/hooks/useDispatch";
import { MapPin, Clock, Wrench, User, CheckCircle, AlertCircle } from "lucide-react";
import clsx from "clsx";

interface Job {
  id: string;
  customer_name: string;
  customer_tier: string;
  address: string;
  appliance_type: string;
  issue_description: string;
  status: string;
  priority: string;
  scheduled_time: string | null;
  assigned_technician: string | null;
}

const STATUS_ICON: Record<string, React.ElementType> = {
  open: AlertCircle,
  assigned: CheckCircle,
  in_progress: Wrench,
  completed: CheckCircle,
};

const STATUS_COLOR: Record<string, string> = {
  open: "text-orange-500",
  assigned: "text-blue-500",
  in_progress: "text-purple-500",
  completed: "text-green-500",
};

export default function JobBoard({ onSelectJob }: { onSelectJob?: (id: string) => void }) {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [filter, setFilter] = useState<string>("all");

  useEffect(() => {
    fetchJobs().then(setJobs).catch(console.error);
    const iv = setInterval(() => fetchJobs().then(setJobs).catch(console.error), 15000);
    return () => clearInterval(iv);
  }, []);

  const filtered = filter === "all" ? jobs : jobs.filter((j) => j.status === filter);

  return (
    <div>
      {/* Filter tabs */}
      <div className="flex gap-2 mb-4 flex-wrap">
        {["all", "open", "assigned", "completed"].map((s) => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            className={clsx(
              "text-xs px-3 py-1.5 rounded-full border transition-colors capitalize",
              filter === s
                ? "bg-blue-600 text-white border-blue-600"
                : "border-gray-200 text-gray-500 hover:border-gray-300"
            )}
          >
            {s}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {filtered.length === 0 && (
          <p className="text-gray-400 text-sm text-center py-8">No jobs found</p>
        )}
        {filtered.map((job) => {
          const StatusIcon = STATUS_ICON[job.status] || AlertCircle;
          return (
            <div
              key={job.id}
              onClick={() => onSelectJob?.(job.id)}
              className={clsx(
                "bg-white rounded-xl border border-gray-200 p-4 shadow-sm",
                onSelectJob && "cursor-pointer hover:border-blue-300 hover:shadow-md transition-all"
              )}
            >
              <div className="flex items-start justify-between gap-2 mb-2">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono text-gray-400">{job.id}</span>
                  <span className={clsx("text-xs px-2 py-0.5 rounded-full font-medium", `priority-${job.priority}`)}>
                    {job.priority}
                  </span>
                  <span className={clsx("text-xs px-2 py-0.5 rounded-full", `tier-${job.customer_tier}`)}>
                    {job.customer_tier}
                  </span>
                </div>
                <div className={clsx("flex items-center gap-1 text-xs font-medium", STATUS_COLOR[job.status])}>
                  <StatusIcon size={12} />
                  {job.status.replace("_", " ")}
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="w-9 h-9 rounded-lg bg-blue-50 flex items-center justify-center flex-shrink-0">
                  <Wrench size={16} className="text-blue-600" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">{job.appliance_type} — {job.customer_name}</p>
                  <p className="text-xs text-gray-500 truncate mt-0.5">{job.issue_description}</p>
                  <div className="flex items-center gap-3 mt-2">
                    <span className="flex items-center gap-1 text-xs text-gray-400">
                      <MapPin size={10} />
                      {job.address.split(",")[0]}
                    </span>
                    {job.scheduled_time && (
                      <span className="flex items-center gap-1 text-xs text-gray-400">
                        <Clock size={10} />
                        {new Date(job.scheduled_time).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                      </span>
                    )}
                    {job.assigned_technician && (
                      <span className="flex items-center gap-1 text-xs text-blue-600">
                        <User size={10} />
                        {job.assigned_technician}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
