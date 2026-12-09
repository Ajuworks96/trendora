import Link from "next/link";
import { CheckCircle2, AlertCircle } from "lucide-react";

interface SiteHeaderProps {
  apiHealthy: boolean;
  versionLabel: string;
}

export function SiteHeader({ apiHealthy, versionLabel }: SiteHeaderProps) {
  return (
    <header className="border-b border-[#dbd5c9] bg-[#f6f3ec]/95">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
        <Link href="/" className="flex items-baseline gap-3">
          <span className="font-grotesk text-base font-semibold tracking-[0.14em] text-[#141311] uppercase">
            TRENDORA AI
          </span>
          <span className="hidden text-xs text-[#5a564e] sm:inline">
            Your Idea. Ready to Post.
          </span>
        </Link>

        <nav className="flex items-center gap-5 text-sm font-medium text-[#5a564e]">
          <Link href="/" className="transition-colors hover:text-[#141311]">
            Studio
          </Link>
          <Link href="/styles" className="transition-colors hover:text-[#141311]">
            Styles
          </Link>
          <Link
            href="/system"
            className="inline-flex items-center gap-1.5 transition-colors hover:text-[#141311]"
            title={`Backend status (${versionLabel})`}
          >
            {apiHealthy ? (
              <CheckCircle2 className="h-3.5 w-3.5 text-[#24573e]" aria-hidden="true" />
            ) : (
              <AlertCircle className="h-3.5 w-3.5 text-[#a64329]" aria-hidden="true" />
            )}
            <span>System</span>
          </Link>
        </nav>
      </div>
    </header>
  );
}
