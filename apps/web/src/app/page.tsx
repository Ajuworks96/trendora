import { HeroComposer } from "@/components/HeroComposer";
import { MakeItMineSection } from "@/components/MakeItMineSection";
import { MomentsSection } from "@/components/MomentsSection";
import { QuickCategories } from "@/components/QuickCategories";
import { TrendingGallery } from "@/components/TrendingGallery";
import { FALLBACK_FORMATS } from "@/data/fallbackFormats";
import { getFormats } from "@/lib/api";

export default async function HomePage() {
  const formatsRes = await getFormats();
  const formats = formatsRes?.formats?.length ? formatsRes.formats : FALLBACK_FORMATS;

  return (
    <>
      <HeroComposer formats={formats} />
      <QuickCategories />
      <TrendingGallery headingText="What's trending" />
      <MakeItMineSection />
      <MomentsSection />
    </>
  );
}
