import Head from "next/head";
import Link from "next/link";
import KPIDashboard from "@/components/KPIDashboard";
import { ArrowLeft, Bot } from "lucide-react";

export default function Dashboard() {
  return (
    <>
      <Head>
        <title>KPI Dashboard · Dispatch Agent</title>
      </Head>
      <div className="min-h-screen bg-gray-50">
        <header className="bg-white border-b border-gray-200 px-6 py-3 flex items-center gap-4">
          <Link href="/" className="flex items-center gap-1.5 text-xs text-gray-500 hover:text-gray-700">
            <ArrowLeft size={13} /> Back to Dispatch
          </Link>
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 bg-blue-600 rounded-lg flex items-center justify-center">
              <Bot size={14} className="text-white" />
            </div>
            <h1 className="text-sm font-semibold text-gray-900">Operational KPI Dashboard</h1>
          </div>
          <p className="text-xs text-gray-400 ml-auto">Auto-refreshes every 30 seconds</p>
        </header>
        <main className="max-w-5xl mx-auto p-6">
          <KPIDashboard />
        </main>
      </div>
    </>
  );
}
