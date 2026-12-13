"use client";

import { Menu } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

export function SiteMenu() {
  const [open, setOpen] = useState(false);

  return (
    <div className="relative">
      <button
        type="button"
        className="inline-flex size-11 items-center justify-center rounded-lg border bg-background"
        aria-label="Menu"
        aria-expanded={open}
        aria-controls="site-menu"
        onClick={() => setOpen((current) => !current)}
      >
        <Menu aria-hidden="true" className="size-5" />
      </button>
      {open ? (
        <nav
          id="site-menu"
          className="absolute right-0 z-20 mt-2 min-w-44 rounded-lg border bg-background p-1 shadow-sm"
        >
          <Link
            href="/dashboard"
            className="block rounded-md px-3 py-2 text-sm font-medium hover:bg-muted"
            onClick={() => setOpen(false)}
          >
            Analytics
          </Link>
        </nav>
      ) : null}
    </div>
  );
}
