import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="border-t border-[#e6e2d8] bg-[#fafaf7] py-10">
      <div className="mx-auto flex max-w-[1320px] flex-col justify-between gap-6 px-4 sm:flex-row sm:items-center sm:px-6 lg:px-8">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-display text-base font-bold tracking-[-0.03em] text-[#171717]">
              TRENDORA
            </span>
            <span className="text-xs text-[#5c5852]">— A creative space for everyone.</span>
          </div>
          <p className="mt-1 font-ui text-xs text-[#5c5852]">
            Crafted for English, മലയാളം, and Manglish creators.
          </p>
        </div>

        <nav aria-label="Footer" className="flex flex-wrap items-center gap-6 font-ui text-xs font-medium text-[#5c5852]">
          <Link href="/" className="hover:text-[#171717]">
            Create
          </Link>
          <Link href="/explore" className="hover:text-[#171717]">
            Explore
          </Link>
          <Link href="/trending" className="hover:text-[#171717]">
            Trending
          </Link>
          <Link href="/creations" className="hover:text-[#171717]">
            My Creations
          </Link>
        </nav>
      </div>
    </footer>
  );
}
