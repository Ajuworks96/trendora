import type { Metadata } from "next";
import "./globals.css";
import { SiteHeader } from "@/components/SiteHeader";
import { getHealth } from "@/lib/api";

export const metadata: Metadata = {
  title: "TRENDORA AI — Your Idea. Ready to Post.",
  description:
    "Transform natural-language ideas in English, Malayalam, and Manglish into social-media-ready creatives.",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const health = await getHealth();

  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-[#f6f3ec] text-[#141311]">
        <SiteHeader
          apiHealthy={health?.status === "ok"}
          versionLabel={health?.version ?? "offline"}
        />
        <main className="flex-1">{children}</main>
        <footer className="border-t border-[#dbd5c9] py-6 text-xs text-[#5a564e]">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 sm:px-6">
            <span>TRENDORA AI — CPU-First Hybrid Creative Platform</span>
            <span>Bundled Typography: SIL Open Font License 1.1</span>
          </div>
        </footer>
      </body>
    </html>
  );
}
