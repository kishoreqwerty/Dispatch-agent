import { useEffect, useRef, useState } from "react";
import { useDispatch, Message } from "@/hooks/useDispatch";
import { Send, Bot, User, AlertTriangle, CheckCircle, Clock, Wrench } from "lucide-react";
import clsx from "clsx";

const QUICK_PROMPTS = [
  "Show me all open jobs",
  "Who should handle job J001?",
  "Find the best tech for the AC repair on Lake Shore Drive",
  "Assign job J002 to the closest available technician",
];

function ConfidenceBadge({ level, score }: { level?: string; score?: number }) {
  if (!level || level === "escalated" || !score) return null;
  return (
    <span className={clsx("text-xs px-2 py-0.5 rounded-full font-medium", `confidence-${level}`)}>
      {level} · {Math.round(score * 100)}%
    </span>
  );
}

function ToolPill({ tool }: { tool: string }) {
  return (
    <span className="inline-flex items-center gap-1 text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded font-mono">
      <Wrench size={10} />
      {tool}
    </span>
  );
}

function MessageBubble({ msg }: { msg: Message }) {
  const isUser = msg.role === "user";

  if (isUser) {
    return (
      <div className="flex justify-end mb-3">
        <div className="chat-bubble-user text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</div>
      </div>
    );
  }

  return (
    <div className="flex gap-2 mb-4">
      <div className="w-7 h-7 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0 mt-1">
        <Bot size={14} className="text-white" />
      </div>
      <div className="flex-1">
        <div className="chat-bubble-agent text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</div>
        {(msg.toolsCalled?.length || msg.escalated) && (
          <div className="flex flex-wrap gap-1.5 mt-2 items-center">
            {msg.toolsCalled?.map((t) => <ToolPill key={t} tool={t} />)}
            {msg.escalated && (
              <span className="inline-flex items-center gap-1 text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded-full font-medium">
                <AlertTriangle size={10} /> Escalated
              </span>
            )}
            {msg.confidenceLevel && !msg.escalated && (
              <ConfidenceBadge level={msg.confidenceLevel} score={msg.confidenceScore} />
            )}
            {msg.decisionTimeMs && (
              <span className="text-xs text-gray-400 flex items-center gap-1">
                <Clock size={10} /> {(msg.decisionTimeMs / 1000).toFixed(1)}s
              </span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function ChatInterface({ jobId }: { jobId?: string }) {
  const { messages, loading, sendMessage } = useDispatch(jobId);
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const submit = () => {
    if (!input.trim() || loading) return;
    sendMessage(input.trim());
    setInput("");
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-1">
        {messages.map((m, i) => (
          <MessageBubble key={i} msg={m} />
        ))}
        {loading && (
          <div className="flex gap-2 mb-4">
            <div className="w-7 h-7 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0">
              <Bot size={14} className="text-white" />
            </div>
            <div className="chat-bubble-agent">
              <div className="flex gap-1 items-center h-5">
                <span className="w-2 h-2 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: "0ms" }} />
                <span className="w-2 h-2 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: "150ms" }} />
                <span className="w-2 h-2 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: "300ms" }} />
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Quick prompts */}
      {messages.length <= 1 && (
        <div className="px-4 pb-2">
          <p className="text-xs text-gray-400 mb-2">Try asking:</p>
          <div className="flex flex-wrap gap-2">
            {QUICK_PROMPTS.map((p) => (
              <button
                key={p}
                onClick={() => sendMessage(p)}
                className="text-xs bg-blue-50 text-blue-700 border border-blue-200 rounded-full px-3 py-1 hover:bg-blue-100 transition-colors"
              >
                {p}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="border-t border-gray-200 p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && submit()}
            placeholder="Ask about dispatch, jobs, or technicians..."
            disabled={loading}
            className="flex-1 border border-gray-300 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:opacity-50"
          />
          <button
            onClick={submit}
            disabled={loading || !input.trim()}
            className="bg-blue-600 text-white rounded-xl px-4 py-2.5 hover:bg-blue-700 disabled:opacity-40 transition-colors"
          >
            <Send size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
