export type Risk = "high" | "caution" | "low";
export type Situation = "nothing" | "clicked" | "shared" | "installed" | "paid";
export type Language = "en" | "hi";

export type Result = {
  risk: Risk;
  kind: string;
  signs: { name: string; quote: string; why: string }[];
  links: { link: string; site: string; risk: string; reasons: string[] }[];
  quotes: string[];
  explanation: string;
  similar: { text: string; similarity: number }[];
  sources: { title: string; text: string; source: string; url: string }[];
  situation: Situation;
  steps: string[];
  used_llm: boolean;
};

export type Check = {
  id: string;
  status: "checking" | "done" | "failed";
  message: string;
  language: Language;
  result: Result | null;
};

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function call<T>(path: string, body?: unknown, headers = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(API + path, {
      method: body === undefined ? "GET" : "POST",
      headers: { "Content-Type": "application/json", ...headers },
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
    });
  } catch {
    throw new Error("Satark's server is not reachable. Check your connection and try again.");
  }
  if (!response.ok) {
    const problem = await response.json().catch(() => null);
    const detail = problem?.detail;
    throw new Error(
      typeof detail === "string" ? detail : "That did not work. Check the message and try again.",
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
