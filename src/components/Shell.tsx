"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  return (
    <>
      <header className="top">
        <Link href="/" className="brand">
          <span className="mark">H</span>
          <span>
            <strong>Halcyon</strong>
            <em>Card desk</em>
          </span>
        </Link>
        <nav>
          <Link href="/" data-active={path === "/" ? "true" : "false"}>
            Talk
          </Link>
          <Link href="/dashboard" data-active={path.startsWith("/dashboard") ? "true" : "false"}>
            Calls
          </Link>
        </nav>
      </header>
      {children}
    </>
  );
}
