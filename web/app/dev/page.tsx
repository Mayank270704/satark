"use client";

import { useState } from "react";
import { call } from "@/lib/api";

type Stats = {
  checks: number; failed: number; risks: Record<string, number>; median_ms: number; slow_ms: number;
  votes_right: number; votes_wrong: number; llm: string; prompts: Record<string, string>;
  steps: { step: string; runs: number; average_ms: number; errors: number; tokens: number }[];
  marked_wrong: { id: string; message: string; risk: string }[];
  evaluations: { llm: string; scams_caught: string; safe_kept_safe: string; median_seconds: number }[];
};

function Table({ title, heads, rows }: { title: string; heads: string[]; rows: (string | number)[][] }) {
  return (
    <section className="mt-10">
      <h2 className="text-2xl font-extrabold">{title}</h2>
      {rows.length === 0 ? <p className="mt-2 text-soft">Nothing yet.</p> : (
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left tabular-nums">
            <thead>
              <tr>{heads.map((h) => <th key={h} className="border-b-2 border-ink py-2 pr-6">{h}</th>)}</tr>
            </thead>
            <tbody>
              {rows.map((row, i) => (
                <tr key={i}>
                  {row.map((cell, j) => <td key={j} className="border-b border-line py-2 pr-6 align-top">{cell}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

const seconds = (ms: number) => `${(ms / 1000).toFixed(1)} s`;

export default function Developer() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState("");

  async function open(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const token = String(new FormData(event.currentTarget).get("token"));
    try {
      setStats(await call<Stats>("/stats", undefined, { "X-Admin-Token": token }));
      setError("");
    } catch (problem) {
      setError((problem as Error).message);
    }
  }

  return (
    <main className="mx-auto max-w-5xl px-5 py-10">
      <h1 className="text-4xl font-extrabold">Satark for developers</h1>
      <form onSubmit={open} className="mt-6 flex flex-wrap items-end gap-3">
        <label className="font-semibold">
          Admin token
          <input
            name="token" type="password" required autoComplete="off"
            className="mt-1 block rounded-md border border-soft px-3 py-2"
          />
        </label>
        <button className="rounded-md bg-ink px-5 py-2.5 font-semibold text-paper">
          {stats ? "Refresh" : "Open"}
        </button>
      </form>
      <p role="alert" className="mt-2 font-semibold text-stop">{error}</p>
      {stats && (
        <>
          <Table
            title="Recent checks" heads={["Measure", "Value"]}
            rows={[
              ["Checks (latest 500)", stats.checks], ["Failed", stats.failed],
              ["Scam / careful / no signs", `${stats.risks.high} / ${stats.risks.caution} / ${stats.risks.low}`],
              ["Median time", seconds(stats.median_ms)], ["Slowest 5% take over", seconds(stats.slow_ms)],
              ["Marked right / wrong", `${stats.votes_right} / ${stats.votes_wrong}`],
              ["LLM", stats.llm],
              ["Prompts", Object.entries(stats.prompts).map(([k, v]) => `${k} ${v}`).join(", ")],
            ]}
          />
          <Table
            title="Steps" heads={["Step", "Runs", "Average time", "Errors", "Tokens"]}
            rows={stats.steps.map((s) => [s.step, s.runs, seconds(s.average_ms), s.errors, s.tokens])}
          />
          <Table
            title="Test scores" heads={["LLM", "Scams caught", "Safe kept safe", "Median time"]}
            rows={stats.evaluations.map((e) => [e.llm, e.scams_caught, e.safe_kept_safe, `${e.median_seconds} s`])}
          />
          <Table
            title="Marked wrong by users" heads={["Result", "Message"]}
            rows={stats.marked_wrong.map((m) => [m.risk, m.message])}
          />
        </>
      )}
    </main>
  );
}
