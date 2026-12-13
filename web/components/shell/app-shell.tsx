"use client";

import {
  BarChart3,
  ChevronLeft,
  CircleHelp,
  Inbox,
  List,
  PenLine,
  Phone,
  type LucideIcon,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

import { FAQS } from "./faqs";

const NAV: { href: string; label: string; icon: LucideIcon }[] = [
  { href: "/", label: "Call", icon: Phone },
  { href: "/dashboard", label: "Analytics", icon: BarChart3 },
  { href: "/dashboard/calls", label: "Call logs", icon: List },
  { href: "/dashboard/handoffs", label: "Handoffs", icon: Inbox },
  { href: "/dashboard/prompts", label: "Prompts", icon: PenLine },
];

const COLLAPSED_KEY = "dhwani.sidebar.collapsed";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname() ?? "/";
  const [collapsed, setCollapsed] = useState(false);
  const [faqOpen, setFaqOpen] = useState(false);
  const [openQuestion, setOpenQuestion] = useState(0);

  useEffect(() => {
    const saved = window.localStorage.getItem(COLLAPSED_KEY);
    if (saved != null) setCollapsed(saved === "1");
    else if (window.innerWidth < 768) setCollapsed(true);
  }, []);

  function setAndSave(next: boolean) {
    setCollapsed(next);
    if (next) setFaqOpen(false);
    window.localStorage.setItem(COLLAPSED_KEY, next ? "1" : "0");
  }

  const expanded = !collapsed;

  return (
    <div className="flex min-h-dvh">
      <aside
        aria-label="Sidebar"
        className="sticky top-0 z-30 flex h-dvh flex-none flex-col gap-1.5 overflow-hidden border-r border-[#ece9e4] bg-[#fbfaf8] px-3 py-4 transition-[width] duration-300"
        style={{ width: expanded ? 300 : 76 }}
      >
        <div className="flex items-center justify-between px-1.5 pb-3">
          {expanded ? (
            <Link href="/" className="font-display text-3xl leading-none">
              Dhwani
            </Link>
          ) : null}
          <button
            type="button"
            onClick={() => setAndSave(expanded)}
            aria-label={expanded ? "Collapse sidebar" : "Expand sidebar"}
            title={expanded ? "Collapse sidebar" : "Expand sidebar"}
            className="flex size-10 items-center justify-center rounded-xl border border-[#e3dfd8] bg-white"
          >
            <ChevronLeft
              aria-hidden="true"
              className="size-[18px] transition-transform duration-300"
              style={{ transform: expanded ? "none" : "rotate(180deg)" }}
            />
          </button>
        </div>
        <nav aria-label="Main" className="flex flex-col gap-1.5">
          {NAV.map((item) => {
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname === item.href ||
                  (item.href !== "/dashboard" &&
                    pathname.startsWith(`${item.href}/`));
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                title={item.label}
                aria-current={active ? "page" : undefined}
                className={navClass(active, expanded)}
              >
                <Icon aria-hidden="true" className="size-5 flex-none" />
                {expanded ? <span>{item.label}</span> : null}
              </Link>
            );
          })}
          <button
            type="button"
            title="FAQs"
            aria-expanded={expanded && faqOpen}
            aria-controls="sidebar-faqs"
            onClick={() => {
              if (collapsed) {
                setAndSave(false);
                setFaqOpen(true);
              } else {
                setFaqOpen((open) => !open);
              }
            }}
            className={`${navClass(false, expanded)} ${expanded && faqOpen ? "bg-[#f1eee9]" : ""}`}
          >
            <CircleHelp aria-hidden="true" className="size-5 flex-none" />
            {expanded ? <span>FAQs</span> : null}
          </button>
        </nav>
        {expanded && faqOpen ? (
          <div
            id="sidebar-faqs"
            className="rise-in flex min-h-0 flex-col gap-1.5 overflow-y-auto py-1 pr-0.5 pl-2"
          >
            {FAQS.map((faq, index) => {
              const open = openQuestion === index;
              return (
                <div
                  key={faq.question}
                  className="overflow-hidden rounded-2xl border border-[#ece9e4] bg-white"
                >
                  <button
                    type="button"
                    aria-expanded={open}
                    onClick={() => setOpenQuestion(open ? -1 : index)}
                    className="flex min-h-11 w-full items-center justify-between gap-2 px-3.5 py-2.5 text-left text-sm font-medium"
                  >
                    <span>{faq.question}</span>
                    <span
                      aria-hidden="true"
                      className="text-lg leading-none text-[#6b6b73]"
                    >
                      {open ? "–" : "+"}
                    </span>
                  </button>
                  {open ? (
                    <p className="px-3.5 pb-3.5 text-sm leading-relaxed text-[#3d3d45]">
                      {faq.answer}
                    </p>
                  ) : null}
                </div>
              );
            })}
          </div>
        ) : null}
        <div className="flex-1" />
        {expanded ? (
          <Link
            href="/privacy"
            className="px-2.5 pb-1 text-xs text-[#5b5b63] underline-offset-4 hover:underline"
          >
            Privacy
          </Link>
        ) : null}
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">{children}</div>
    </div>
  );
}

function navClass(active: boolean, expanded: boolean): string {
  return [
    "flex h-12 w-full items-center gap-3.5 rounded-2xl text-[15px] font-medium transition-colors",
    expanded ? "justify-start px-3.5" : "justify-center px-0",
    active ? "bg-[#2a2c33] text-white" : "text-[#1f1f1f] hover:bg-[#f1eee9]",
  ].join(" ");
}
