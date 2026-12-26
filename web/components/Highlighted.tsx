/** The message with its suspicious words marked in place. */
export function Highlighted({ text, phrases }: { text: string; phrases: string[] }) {
  const lower = text.toLowerCase();
  const spans = phrases
    .map((p) => p.trim())
    .filter((p) => p.length > 2)
    .map((p) => ({ from: lower.indexOf(p.toLowerCase()), size: p.length }))
    .filter((s) => s.from >= 0)
    .map((s) => ({ from: s.from, to: s.from + s.size }))
    .sort((a, b) => a.from - b.from);

  const parts: React.ReactNode[] = [];
  let at = 0;
  for (const { from, to } of spans) {
    if (to <= at) continue;
    const begin = Math.max(from, at);
    parts.push(text.slice(at, begin), <mark key={begin}>{text.slice(begin, to)}</mark>);
    at = to;
  }
  parts.push(text.slice(at));
  return <>{parts}</>;
}
