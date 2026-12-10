import { MomentsSection } from "@/components/MomentsSection";
import { TrendingGallery } from "@/components/TrendingGallery";

export default function ExplorePage() {
  return (
    <div className="pt-4">
      <section className="mx-auto max-w-[1320px] px-4 pt-8 sm:px-6 lg:px-8">
        <span className="inline-block rounded-lg bg-[#DDD6FE] px-3 py-1 font-ui text-xs font-semibold text-[#171717]">
          Explore
        </span>
        <h1 className="font-display mt-3 text-4xl font-bold tracking-[-0.035em] text-[#171717] sm:text-5xl">
          Find a mood before you even type.
        </h1>
        <p className="font-ui mt-3 max-w-2xl text-base text-[#5c5852]">
          Browse moments, bilingual Malayalam typography, and editorial photography directions.
        </p>
      </section>

      <MomentsSection />
      <TrendingGallery headingText="Curated visual directions" />
    </div>
  );
}
