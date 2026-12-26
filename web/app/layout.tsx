import type { Metadata } from "next";
import { Mukta } from "next/font/google";
import "./globals.css";

const mukta = Mukta({
  subsets: ["latin", "devanagari"],
  weight: ["400", "600", "800"],
  variable: "--font-mukta",
});

export const metadata: Metadata = {
  title: "Satark: check a suspicious message",
  description: "Paste a message to see if it looks like a scam, why, and what to do next.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={mukta.variable}>
      <body className="font-sans text-lg leading-relaxed antialiased">{children}</body>
    </html>
  );
}
