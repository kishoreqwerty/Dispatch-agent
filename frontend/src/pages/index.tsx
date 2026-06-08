import { useState } from "react";
import Head from "next/head";
import Link from "next/link";
import ChatInterface from "@/components/ChatInterface";
import JobBoard from "@/components/JobBoard";
import AuditLog from "@/components/AuditLog";
import { Bot, Briefcase, ClipboardList, BarChart2 } from "lucide-react";
import clsx from "clsx";

type Tab = "jobs" | "audit";

export default function Home() {
  const [selectedJobId, setSelectedJobId] = useState<string | undefined>();
  const [sideTab, setSideTab] = useState<Tab>("jobs");

  return (
    <>
      <Head>
        <title>Field Service Dispatch Agent</title>
      </Head>
      <div className="flex flex-col h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <Bot size={18} className="text-white" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-gray-900">Field Service Dispatch Agent</h1>
              <p className="text-xs text-gray-400">Powered by Claude · AI-driven workflow automation</p>
            </div>
          </div>
          <Link
            href="/dashboard"
            className="flex items-center gap-1.5 text-xs text-blue-600 border border-blue-200 rounded-lg px-3 py-1.5 hover:bg-blue-50 transition-colors"
          >
            <BarChart2 size={13} />
            KPI Dashboard
          </Link>
        </header>

        <div className="flex flex-1 overflow-hidden">
          {/* Left sidebar */}
          <div className="w-80 border-r border-gray-200 bg-white flex flex-col">
            {/* Sidebar tabs */}
            <div className="flex border-b border-gray-200">
              {(["jobs", "audit"] as Tab[]).map((t) => (
                <button
                  key={t}
                  onClick={() => setSideTab(t)}
                  className={clsx(
                    "flex-1 py-2.5 text-xs font-medium flex items-center justify-center gap-1.5 transition-colors",
                    sideTab === t
                      ? "text-blue-600 border-b-2 border-blue-600"
                      : "text-gray-400 hover:text-gray-600"
                  )}
                >
                  {t === "jobs" ? <Briefcase size={13} /> : <ClipboardList size={13} />}
                  {t === "jobs" ? "Open Jobs" : "Audit Log"}
                </button>
              ))}
            </div>

            <div className="flex-1 overflow-y-auto p-3">
              {sideTab === "jobs" && (
                <JobBoard onSelectJob={(id) => setSelectedJobId(id)} />
              )}
              {sideTab === "audit" && <AuditLog />}
            </div>
          </div>

          {/* Chat */}
          <div className="flex-1 flex flex-col">
            {selectedJobId && (
              <div className="bg-blue-50 border-b border-blue-200 px-4 py-2 flex items-center justify-between">
                <p className="text-xs text-blue-700">
                  Context set to job <span className="font-mono font-semibold">{selectedJobId}</span> — agent will focus on this job
                </p>
                <button onClick={() => setSelectedJobId(undefined)} className="text-xs text-blue-500 hover:text-blue-700">
                  Clear
                </button>
              </div>
            )}
            <ChatInterface jobId={selectedJobId} />
          </div>
        </div>
      </div>
    </>
  );
}
