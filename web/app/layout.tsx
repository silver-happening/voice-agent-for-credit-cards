import type { Metadata } from "next";
import { DM_Sans, Geist_Mono, Instrument_Serif } from "next/font/google";

import { AppShell } from "@/components/shell/app-shell";
import "./globals.css";

const bodySans = DM_Sans({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const display = Instrument_Serif({
  variable: "--font-display",
  subsets: ["latin"],
  weight: "400",
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Dhwani",
  description:
    "Concept prototype of an HDFC Bank credit-card voice agent. Not a live HDFC Bank service.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${bodySans.variable} ${display.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full bg-[#fbfaf8] text-[#1f1f1f]">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
