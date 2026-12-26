"use client";

import { useState } from "react";
import { call, type Language } from "@/lib/api";

const FIELDS = [
  { key: "amount", en: "Amount lost", hi: "Kitne paise gaye" },
  { key: "when", en: "Date and time", hi: "Tareekh aur samay" },
  { key: "paid_through", en: "Bank, UPI app or card", hi: "Bank, UPI app ya card" },
  { key: "reference", en: "Transaction or UTR number", hi: "Transaction ya UTR number" },
  { key: "contact", en: "Fraudster's number or UPI ID", hi: "Thag ka number ya UPI ID" },
] as const;

const TEXT = {
  en: {
    note: "This writes a draft for you to copy. Satark does not save it or send it.",
    details: "What happened", make: "Write the draft", copy: "Copy draft", copied: "Copied",
    draft: "Your draft", manual: "Copying is blocked. Select the text and copy it.",
  },
  hi: {
    note: "Ye aapke liye draft likhta hai. Satark ise na save karta hai na kahin bhejta hai.",
    details: "Kya hua tha", make: "Draft banayein", copy: "Draft copy karein", copied: "Copy ho gaya",
    draft: "Aapka draft", manual: "Copy nahi hua. Text select karke copy karein.",
  },
};

const box = "mt-1 w-full rounded-md border border-soft bg-paper px-3 py-2";

export function Complaint({ id, language }: { id: string; language: Language }) {
  const t = TEXT[language];
  const [draft, setDraft] = useState("");
  const [note, setNote] = useState("");

  async function make(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const loss = Object.fromEntries(new FormData(event.currentTarget));
    try {
      setDraft((await call<{ draft: string }>(`/checks/${id}/complaint`, loss)).draft);
      setNote("");
    } catch (error) {
      setNote((error as Error).message);
    }
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(draft);
      setNote(t.copied);
    } catch {
      setNote(t.manual);
    }
  }

  return (
    <div className="mt-4">
      <p className="text-soft">{t.note}</p>
      <form onSubmit={make} className="mt-4 grid gap-4 sm:grid-cols-2">
        {FIELDS.map((f) => (
          <label key={f.key} className="block font-semibold">
            {f[language]}
            <input name={f.key} maxLength={60} className={`${box} font-normal`} />
          </label>
        ))}
        <label className="block font-semibold sm:col-span-2">
          {t.details}
          <textarea name="details" rows={3} maxLength={1500} className={`${box} font-normal`} />
        </label>
        <button className="rounded-md bg-ink px-5 py-3 font-semibold text-paper sm:justify-self-start">
          {t.make}
        </button>
      </form>
      {draft && (
        <div className="mt-6">
          <label className="block font-semibold">
            {t.draft}
            <textarea
              value={draft} rows={14} onChange={(e) => setDraft(e.target.value)}
              className={`${box} font-normal`}
            />
          </label>
          <button onClick={copy} className="mt-3 rounded-md border-2 border-ink px-5 py-2 font-semibold">
            {t.copy}
          </button>
        </div>
      )}
      <p role="status" className="mt-2 min-h-7">{note}</p>
    </div>
  );
}
