"use client";

import { useEffect, useRef, useState } from "react";
import { ResultView } from "@/components/ResultView";
import { call, type Check, type Language } from "@/lib/api";
import { EXAMPLES, WORDS } from "@/lib/words";

export default function Home() {
  const [language, setLanguage] = useState<Language>("en");
  const [message, setMessage] = useState("");
  const [check, setCheck] = useState<Check | null>(null);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");
  const results = useRef<HTMLDivElement>(null);
  const t = WORDS[language];
  const running = check?.status === "checking";

  // Ask for progress once a second until the check ends.
  useEffect(() => {
    if (!check || !running) return;
    const timer = setTimeout(async () => {
      try {
        setCheck(await call<Check>(`/checks/${check.id}`));
      } catch (problem) {
        setError((problem as Error).message);
        setCheck({ ...check, status: "failed" });
      }
    }, 1000);
    return () => clearTimeout(timer);
  }, [check, running]);

  const shown = Boolean(check?.result);
  useEffect(() => {
    if (shown) results.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [shown, check?.id]);

  async function start(event: React.FormEvent) {
    event.preventDefault();
    setStarting(true);
    setError("");
    setCheck(null);
    try {
      const { id } = await call<{ id: string }>("/checks", { message, language });
      setCheck({ id, status: "checking", message: "", language, result: null });
    } catch (problem) {
      setError((problem as Error).message);
    } finally {
      setStarting(false);
    }
  }

  function again() {
    setCheck(null);
    setMessage("");
    window.scrollTo({ top: 0 });
    document.getElementById("message")?.focus();
  }

  return (
    <main lang={language === "hi" ? "hi-Latn" : "en"}>
      <div className="bg-signal">
        <div className="mx-auto max-w-5xl px-5 pt-5 pb-12">
          <div className="flex items-center justify-between">
            <p className="text-2xl font-extrabold">Satark <span lang="hi">सतर्क</span></p>
            <div className="flex gap-1" role="group" aria-label="Language">
              {(["en", "hi"] as const).map((l) => (
                <button
                  key={l} onClick={() => setLanguage(l)} aria-pressed={language === l}
                  className="rounded-full px-3 py-1 font-semibold aria-pressed:bg-ink aria-pressed:text-paper"
                >
                  {l === "en" ? "English" : "Hinglish"}
                </button>
              ))}
            </div>
          </div>

          <h1 className="mt-10 max-w-3xl text-5xl leading-[1.05] font-extrabold text-balance sm:text-6xl">
            {t.title}
          </h1>
          <p className="mt-4 max-w-xl text-xl">{t.intro}</p>

          <form onSubmit={start} className="mt-8">
            <label htmlFor="message" className="font-extrabold">{t.label}</label>
            <textarea
              id="message" value={message} onChange={(e) => setMessage(e.target.value)}
              rows={5} maxLength={4000} required placeholder={t.placeholder}
              className="mt-2 block w-full rounded-lg border-2 border-ink bg-paper px-4 py-3 placeholder:text-soft"
            />
            <div className="mt-4 flex flex-wrap items-center gap-x-6 gap-y-3">
              <button
                disabled={starting || running}
                className="rounded-lg bg-ink px-7 py-3 text-xl font-extrabold text-paper disabled:opacity-60"
              >
                {starting || running ? t.checking : t.check}
              </button>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
                <span>{t.examples}:</span>
                {EXAMPLES.map((e) => (
                  <button
                    key={e.name} type="button" onClick={() => setMessage(e.text)}
                    className="font-semibold underline underline-offset-4"
                  >
                    {e.name}
                  </button>
                ))}
              </div>
            </div>
            <p className="mt-4 max-w-2xl text-base">{t.privacy}</p>
          </form>
          <p role="alert" className="mt-2 font-semibold text-stop">
            {error || (check?.status === "failed" && !shown ? t.failed : "")}
          </p>
        </div>
      </div>

      <div ref={results}>
        {check?.result && (
          <>
            <ResultView key={check.id} check={check} onChange={setCheck} />
            <div className="mx-auto max-w-5xl px-5 pb-14">
              <button onClick={again} className="rounded-lg border-2 border-ink px-6 py-3 font-extrabold">
                {t.again}
              </button>
            </div>
          </>
        )}
      </div>
    </main>
  );
}
