import { useEffect, useState } from "react";
import { fetchAuditLog } from "@/hooks/useDispatch";
import { AlertTriangle, CheckCircle, Clock, Wrench } from "lucide-react";
import clsx from "clsx";

interface AuditEntry {
  id: string;
  session_id: string;
  job_id: string | null;
  user_message: string;
  agent_response: string;
  tools_called: string;
  confidence_level: string | null;
  confidence_score: number;
  escalated: boolean;
  decision_time_ms: number;
  created_at: string;
}

export default function AuditLog() {
  const [entries, setEntries] = useState<AuditEntry[]>([]);
  const [expanded, setExpanded] = useState<string | null>(null);

  useEffect(() => {
    fetchAuditLog().then(setEntries).catch(console.error);
    const iv = setInterval(() => fetchAuditLog().then(setEntries).catch(console.error), 20000);
    return () => clearInterval(iv);
  }, []);

  return (
    <div className="space-y-2">
      {entries.length === 0 && (
        <p className="text-gray-400 text-sm text-center py-8">No decisions logged yet. Start chatting with the agent.</p>
      )}
      {entries.map((entry) => {
        const tools = (() => { try { return JSON.parse(entry.tools_called || "[]"); } catch { return []; } })();
        const isExpanded = expanded === entry.id;
        return (
          <div
            key={entry.id}
            className="bg-white rounded-xl border border-gray-200 overflow-hidden shadow-sm"
          >
            <button
              onClick={() => setExpanded(isExpanded ? null : entry.id)}
              className="w-full text-left p-3 hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2 min-w-0">
                  {entry.escalated ? (
                    <AlertTriangle size={14} className="text-red-500 flex-shrink-0" />
                  ) : (
                    <CheckCircle size={14} className="text-green-500 flex-shrink-0" />
                  )}
                  <p className="text-sm text-gray-800 truncate">{entry.user_message}</p>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  {entry.confidence_level && (
                    <span className={clsx("text-xs px-2 py-0.5 rounded-full font-medium", `confidence-${entry.confidence_level}`)}>
                      {Math.round(entry.confidence_score * 100)}%
                    </span>
                  )}
                  <span className="text-xs text-gray-400 flex items-center gap-1">
                    <Clock size={10} />
                    {(entry.decision_time_ms / 1000).toFixed(1)}s
                  </span>
                </div>
              </div>
              {tools.length > 0 && (
                <div className="flex gap-1 mt-1.5 flex-wrap">
                  {tools.map((t: string) => (
                    <span key={t} className="text-xs text-gray-400 flex items-center gap-0.5">
                      <Wrench size={9} />
                      {t}
                    </span>
                  ))}
                </div>
              )}
            </button>

            {isExpanded && (
              <div className="border-t border-gray-100 p-3 bg-gray-50 space-y-2">
                <div>
                  <p className="text-xs font-medium text-gray-500 mb-1">Agent response</p>
                  <p className="text-xs text-gray-700 whitespace-pre-wrap leading-relaxed">{entry.agent_response}</p>
                </div>
                <div className="flex items-center gap-4 text-xs text-gray-400">
                  <span>Session: {entry.session_id.slice(0, 8)}…</span>
                  {entry.job_id && <span>Job: {entry.job_id}</span>}
                  <span>{new Date(entry.created_at).toLocaleString()}</span>
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
