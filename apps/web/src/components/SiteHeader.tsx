"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Bookmark, Menu, X } from "lucide-react";
import { useCreations } from "@/components/CreationsContext";

export function SiteHeader() {
  const pathname = usePathname();
  const { savedIds } = useCreations();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navLinks = [
    { href: "/", label: "Create", active: pathname === "/" },
    { href: "/explore", label: "Explore", active: pathname === "/explore" },
    { href: "/trending", label: "Trending", active: pathname === "/trending" },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-[#e6e2d8] bg-[#fafaf7]/95 backdrop-blur-xs">
      <div className="mx-auto flex h-16 max-w-[1320px] items-center justify-between px-4 sm:px-6 lg:px-8">
        {/* Left: Custom TRENDORA Wordmark */}
        <Link
          href="/"
          className="inline-flex items-center gap-2.5 text-[#171717]"
          aria-label="TRENDORA home"
        >
          <svg
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            aria-hidden="true"
            className="shrink-0"
          >
            <rect x="2" y="3" width="20" height="5" fill="#171717" />
            <rect x="9.5" y="10" width="5" height="11" fill="#171717" />
            <circle cx="19" cy="18.5" r="3" fill="#FF765F" />
          </svg>
          <span className="font-display text-lg font-bold tracking-[-0.03em] text-[#171717]">
            TRENDORA
          </span>
        </Link>

        {/* Center: Minimal Consumer Navigation */}
        <nav
          aria-label="Primary"
          className="hidden items-center gap-8 md:flex"
        >
          {navLinks.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`font-ui relative py-1 text-sm font-medium transition-colors ${
                item.active
                  ? "text-[#171717]"
                  : "text-[#5c5852] hover:text-[#171717]"
              }`}
            >
              {item.label}
              {item.active ? (
                <span className="absolute right-0 bottom-0 left-0 h-0.5 bg-[#171717]" />
              ) : null}
            </Link>
          ))}
        </nav>

        {/* Right: My Creations + Mobile Menu Trigger */}
        <div className="flex items-center gap-2">
          <Link
            href="/creations"
            className={`font-ui inline-flex items-center gap-2 rounded-lg border px-3.5 py-2 text-sm font-medium transition-colors ${
              pathname === "/creations"
                ? "border-[#171717] bg-[#171717] text-[#fafaf7]"
                : "border-[#e6e2d8] bg-white text-[#171717] hover:border-[#171717]"
            }`}
          >
            <Bookmark className="h-4 w-4" aria-hidden="true" />
            <span>My Creations</span>
            {savedIds.length > 0 ? (
              <span
                className={`inline-flex h-5 min-w-5 items-center justify-center rounded-full px-1.5 text-xs font-semibold ${
                  pathname === "/creations"
                    ? "bg-[#F6DF85] text-[#171717]"
                    : "bg-[#DDD6FE] text-[#171717]"
                }`}
              >
                {savedIds.length}
              </span>
            ) : null}
          </Link>

          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            className="inline-flex h-10 w-10 items-center justify-center rounded-lg border border-[#e6e2d8] bg-white text-[#171717] md:hidden"
            aria-label={mobileOpen ? "Close menu" : "Open menu"}
            aria-expanded={mobileOpen}
          >
            {mobileOpen ? (
              <X className="h-5 w-5" aria-hidden="true" />
            ) : (
              <Menu className="h-5 w-5" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {/* Compact Mobile Drawer */}
      {mobileOpen ? (
        <nav
          aria-label="Mobile"
          className="border-t border-[#e6e2d8] bg-[#fafaf7] px-4 py-3 md:hidden"
        >
          <div className="flex flex-col gap-1">
            {navLinks.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileOpen(false)}
                className={`font-ui rounded-lg px-3 py-2.5 text-base font-medium ${
                  item.active
                    ? "bg-[#171717] text-[#fafaf7]"
                    : "text-[#171717] hover:bg-[#f2efe9]"
                }`}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </nav>
      ) : null}
    </header>
  );
}
