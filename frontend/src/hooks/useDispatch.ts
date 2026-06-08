import { useState, useCallback } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Message {
  role: "user" | "agent";
  content: string;
  toolsCalled?: string[];
  confidenceScore?: number;
  confidenceLevel?: string;
  escalated?: boolean;
  decisionTimeMs?: number;
  timestamp: Date;
}

export function useDispatch(jobId?: string) {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "agent",
      content:
        "Hi! I'm your AI dispatch assistant. Ask me to find the best technician for any open job, check technician availability, or review job assignments.\n\nTry: *\"Who should handle job J001?\"* or *\"Show me all open jobs\"*",
      timestamp: new Date(),
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => crypto.randomUUID());

  const sendMessage = useCallback(
    async (text: string) => {
      const userMsg: Message = { role: "user", content: text, timestamp: new Date() };
      setMessages((prev) => [...prev, userMsg]);
      setLoading(true);

      // Build history for multi-turn context
      const history = messages
        .filter((m) => m.role !== "agent" || m.content !== messages[0].content)
        .map((m) => ({
          role: m.role === "user" ? "user" : "assistant",
          content: m.content,
        }));

      try {
        const res = await fetch(`${API}/api/dispatch/chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message: text,
            session_id: sessionId,
            job_id: jobId,
            conversation_history: history,
          }),
        });

        if (!res.ok) throw new Error(`API error: ${res.status}`);
        const data = await res.json();

        const agentMsg: Message = {
          role: "agent",
          content: data.response,
          toolsCalled: data.tools_called,
          confidenceScore: data.confidence_score,
          confidenceLevel: data.confidence_level,
          escalated: data.escalated,
          decisionTimeMs: data.decision_time_ms,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, agentMsg]);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          {
            role: "agent",
            content: `Error: ${err instanceof Error ? err.message : "Unknown error"}. Check that the backend is running.`,
            timestamp: new Date(),
          },
        ]);
      } finally {
        setLoading(false);
      }
    },
    [messages, sessionId, jobId]
  );

  return { messages, loading, sendMessage };
}

export async function fetchJobs() {
  const res = await fetch(`${API}/api/jobs/all`);
  return res.json();
}

export async function fetchKPIs() {
  const res = await fetch(`${API}/api/metrics/kpis`);
  return res.json();
}

export async function fetchAuditLog() {
  const res = await fetch(`${API}/api/dispatch/audit?limit=30`);
  return res.json();
}
