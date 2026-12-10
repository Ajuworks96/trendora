import { MakeItMineSection } from "@/components/MakeItMineSection";
import { TrendingGallery } from "@/components/TrendingGallery";

export default function TrendingPage() {
  return (
    <div className="pt-4">
      <section className="mx-auto max-w-[1320px] px-4 pt-8 sm:px-6 lg:px-8">
        <span className="inline-block rounded-lg bg-[#F6DF85] px-3 py-1 font-ui text-xs font-semibold text-[#171717]">
          Curated Collection
        </span>
        <h1 className="font-display mt-3 text-4xl font-bold tracking-[-0.035em] text-[#171717] sm:text-5xl">
          What&apos;s trending right now
        </h1>
        <p className="font-ui mt-3 max-w-2xl text-base text-[#5c5852]">
          Handpicked poster compositions, 35mm stories, and Malayalam layouts crafted for Instagram
          and WhatsApp.
        </p>
      </section>

      <TrendingGallery headingText="Trending styles" />
      <MakeItMineSection />
    </div>
  );
}
