"use client";

import { useState } from "react";
import { call, type Check, type Risk, type Situation } from "@/lib/api";
import { WHY_HI, WORDS } from "@/lib/words";
import { Complaint } from "./Complaint";
import { Highlighted } from "./Highlighted";

const TONE: Record<Risk, string> = { high: "bg-stop", caution: "bg-slow", low: "bg-go" };
const SITUATIONS: Situation[] = ["nothing", "clicked", "shared", "installed", "paid"];

export function ResultView({ check, onChange }: { check: Check; onChange: (c: Check) => void }) {
  const t = WORDS[check.language];
  const result = check.result!;
  const [voted, setVoted] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const finished = check.status === "done";
  const risky = result.risk !== "low";
  const spam = result.kind === "spam";
  const phrases = !risky ? [] : [
    ...result.signs.map((s) => s.quote),
    ...result.quotes,
    ...result.links.filter((l) => l.risk === "high").map((l) => l.link),
  ];

  async function tell(situation: Situation) {
    setBusy(true);
    setError("");
    try {
      onChange(await call<Check>(`/checks/${check.id}/answer`, { situation }));
    } catch (problem) {
      setError((problem as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function vote(correct: boolean) {
    try {
      await call(`/checks/${check.id}/feedback`, { correct });
      setVoted(true);
    } catch (problem) {
      setError((problem as Error).message);
    }
  }

  return (
    <article>
      <header className={`${spam ? "bg-spam" : TONE[result.risk]} text-paper`}>
        <div className="mx-auto max-w-5xl px-5 py-8">
          <h2 className="text-4xl leading-tight font-extrabold sm:text-5xl">
            {spam ? t.spam : t.risk[result.risk]}
          </h2>
          {result.explanation && check.language === "en" && (
            <p className="mt-3 max-w-prose text-xl">{result.explanation}</p>
          )}
          {check.status === "checking" && <p className="mt-3">{t.deeper}</p>}
        </div>
      </header>

      <div className="mx-auto grid max-w-5xl gap-x-14 gap-y-10 px-5 py-10 md:grid-cols-2">
        <div className="space-y-8">
          <section>
            <h3 className="text-xl font-extrabold">{t.received}</h3>
            <p className="mt-3 rounded-2xl rounded-bl-none bg-line/60 px-5 py-4 [overflow-wrap:anywhere] whitespace-pre-wrap">
              <Highlighted text={check.message} phrases={phrases} />
            </p>
          </section>

          {result.signs.length > 0 && (
            <section>
              <h3 className="text-xl font-extrabold">{t.why}</h3>
              <ul className="mt-2 list-disc space-y-2 pl-5">
                {result.signs.map((s) => (
                  <li key={s.name}>
                    {check.language === "hi" ? (WHY_HI[s.name] ?? s.why) : s.why}
                  </li>
                ))}
              </ul>
            </section>
          )}

          {result.links.length > 0 && (
            <section>
              <h3 className="text-xl font-extrabold">{t.links}</h3>
              {result.links.map((l) => (
                <div key={l.link} className="mt-2">
                  <p className="font-semibold [overflow-wrap:anywhere]">{l.link}</p>
                  <p>{l.reasons.join(" ")}</p>
                </div>
              ))}
            </section>
          )}

          {result.similar.length > 0 && (
            <section>
              <h3 className="text-xl font-extrabold">{t.similar}</h3>
              <p className="mt-2 text-soft [overflow-wrap:anywhere]">{result.similar[0].text}</p>
            </section>
          )}
        </div>

        <div className="space-y-8">
          {risky && finished && (
            <fieldset disabled={busy}>
              <legend className="text-xl font-extrabold">{t.done}</legend>
              <div className="mt-3 flex flex-wrap gap-2">
                {SITUATIONS.map((s) => (
                  <button
                    key={s} onClick={() => tell(s)} aria-pressed={result.situation === s}
                    className="rounded-full border-2 border-ink px-4 py-1.5 font-semibold aria-pressed:bg-ink aria-pressed:text-paper"
                  >
                    {t.situations[s]}
                  </button>
                ))}
              </div>
            </fieldset>
          )}

          {result.steps.length > 0 && (
            <section aria-live="polite">
              <h3 className="text-xl font-extrabold">{t.steps}</h3>
              {result.situation === "paid" && (
                <a
                  href="tel:1930"
                  className="mt-3 inline-block rounded-md bg-stop px-6 py-3 text-xl font-extrabold text-paper"
                >
                  {t.emergency}
                </a>
              )}
              <ol className="mt-3 list-decimal space-y-3 pl-6 marker:font-extrabold">
                {result.steps.map((s) => <li key={s} className="pl-1">{s}</li>)}
              </ol>
            </section>
          )}

          {result.sources.length > 0 && (
            <section>
              <h3 className="text-xl font-extrabold">{t.advice}</h3>
              {result.sources.map((s) => (
                <div key={s.title} className="mt-3 border-t border-line pt-3">
                  <p className="font-semibold">{s.title}</p>
                  <p>{s.text}</p>
                  <a href={s.url} target="_blank" rel="noreferrer" className="underline underline-offset-4">
                    {s.source}
                  </a>
                </div>
              ))}
            </section>
          )}

          {["paid", "shared"].includes(result.situation) && (
            <details className="border-t-2 border-ink pt-4">
              <summary className="cursor-pointer text-xl font-extrabold">{t.complaint}</summary>
              <Complaint id={check.id} language={check.language} />
            </details>
          )}

          {finished && (
            <div className="flex flex-wrap items-center gap-3 border-t border-line pt-4" role="status">
              {voted ? t.thanks : (
                <>
                  <span>{t.right}</span>
                  <button onClick={() => vote(true)} className="px-2 font-semibold underline underline-offset-4">{t.yes}</button>
                  <button onClick={() => vote(false)} className="px-2 font-semibold underline underline-offset-4">{t.no}</button>
                </>
              )}
            </div>
          )}
          {error && <p role="alert" className="font-semibold text-stop">{error}</p>}
        </div>
      </div>
    </article>
  );
}
