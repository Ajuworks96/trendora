"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowUpRight, Heart } from "lucide-react";
import { useCreations } from "@/components/CreationsContext";
import {
  CURATED_CREATIVES,
  TRENDING_CATEGORIES,
  type CuratedCreativeItem,
  type TrendingCategory,
} from "@/data/curatedCreatives";

interface TrendingGalleryProps {
  initialCategory?: TrendingCategory;
  headingText?: string;
  limitItems?: number;
}

export function TrendingGallery({
  initialCategory = "All",
  headingText = "What's trending",
  limitItems,
}: TrendingGalleryProps) {
  const router = useRouter();
  const [activeCategory, setActiveCategory] = useState<TrendingCategory>(initialCategory);
  const { openLightbox, toggleSaved, isSaved, applyComposerPreset } = useCreations();

  const filtered =
    activeCategory === "All"
      ? CURATED_CREATIVES
      : CURATED_CREATIVES.filter((item) => item.category === activeCategory);

  const visibleItems = limitItems ? filtered.slice(0, limitItems) : filtered;

  function handleUseStyle(e: React.MouseEvent, item: CuratedCreativeItem) {
    e.stopPropagation();
    applyComposerPreset({
      prompt: item.samplePrompt,
      formatKey: item.recommendedFormatKey,
      styleId: item.id,
      styleName: item.styleName,
    });
    if (window.location.pathname !== "/") {
      router.push("/#create-composer");
    } else {
      const target = document.getElementById("create-composer");
      target?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  return (
    <section id="trending-gallery" className="mx-auto max-w-[1320px] px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="font-display text-3xl font-bold tracking-[-0.03em] text-[#171717] sm:text-4xl">
            {headingText}
          </h2>
          <p className="font-ui mt-2 text-sm text-[#5c5852] sm:text-base">
            Curated directions crafted with real typography and photography. Tap any piece to make it yours.
          </p>
        </div>
      </div>

      {/* Category Filter Ribbon */}
      <div
        role="tablist"
        aria-label="Filter creative styles"
        className="mt-6 flex items-center gap-2 overflow-x-auto pb-2 no-scrollbar"
      >
        {TRENDING_CATEGORIES.map((category) => {
          const active = activeCategory === category;
          return (
            <button
              key={category}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => setActiveCategory(category)}
              className={`font-ui shrink-0 rounded-xl border px-3.5 py-2 text-xs font-semibold transition-colors sm:text-sm ${
                active
                  ? "border-[#171717] bg-[#171717] text-[#fafaf7]"
                  : "border-[#e6e2d8] bg-white text-[#5c5852] hover:border-[#171717] hover:text-[#171717]"
              }`}
            >
              {category}
            </button>
          );
        })}
      </div>

      {/* Editorial Masonry Gallery */}
      <div className="mt-8 columns-2 gap-4 sm:gap-5 md:columns-3 lg:columns-4">
        {visibleItems.map((item) => {
          const saved = isSaved(item.id);
          return (
            <article
              key={item.id}
              className="group mb-5 break-inside-avoid overflow-hidden rounded-2xl border border-[#e6e2d8] bg-white transition-all duration-300 hover:-translate-y-0.5 hover:border-[#171717]/30 hover:shadow-[0_14px_32px_rgba(23,23,23,0.08)]"
            >
              {/* Artwork Canvas */}
              <div
                role="button"
                tabIndex={0}
                onClick={() => openLightbox(item)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    openLightbox(item);
                  }
                }}
                aria-label={`Open ${item.styleName} full preview`}
                className="relative cursor-pointer overflow-hidden bg-[#f2efe9]"
              >
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={item.imageSrc}
                  alt={`${item.styleName} — ${item.category}`}
                  width={item.width}
                  height={item.height}
                  loading="lazy"
                  className="block w-full object-cover transition-transform duration-500 group-hover:scale-[1.02]"
                />

                {/* Top-Right Save Action */}
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    toggleSaved(item.id);
                  }}
                  aria-label={saved ? `Remove ${item.styleName} from saved` : `Save ${item.styleName}`}
                  className={`absolute top-3 right-3 inline-flex h-9 w-9 items-center justify-center rounded-full border transition-all ${
                    saved
                      ? "border-[#FF765F] bg-[#FF765F] text-white"
                      : "border-white/50 bg-[#171717]/55 text-white opacity-90 hover:bg-[#171717] sm:opacity-0 sm:group-hover:opacity-100"
                  }`}
                >
                  <Heart
                    className={`h-4 w-4 ${saved ? "fill-white" : ""}`}
                    aria-hidden="true"
                  />
                </button>

                {/* Hover Use Style Button on Desktop */}
                <div className="pointer-events-none absolute inset-x-3 bottom-3 hidden translate-y-2 opacity-0 transition-all duration-200 group-hover:translate-y-0 group-hover:opacity-100 sm:block">
                  <button
                    type="button"
                    onClick={(e) => handleUseStyle(e, item)}
                    className="pointer-events-auto inline-flex w-full items-center justify-center gap-1.5 rounded-xl bg-[#fafaf7]/95 px-3 py-2 text-xs font-semibold text-[#171717] shadow-sm transition-colors hover:bg-[#F6DF85]"
                  >
                    <span>Use this style</span>
                    <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </button>
                </div>
              </div>

              {/* Card Metadata + Mobile Touch Action */}
              <div className="flex items-center justify-between gap-2 p-3 sm:p-3.5">
                <div className="min-w-0">
                  <h3 className="font-display truncate text-sm font-semibold text-[#171717]">
                    {item.styleName}
                  </h3>
                  <p className="font-ui truncate text-xs text-[#5c5852]">{item.category}</p>
                </div>

                <button
                  type="button"
                  onClick={(e) => handleUseStyle(e, item)}
                  className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-[#f2efe9] px-2.5 py-1.5 text-[11px] font-semibold text-[#171717] transition-colors hover:bg-[#171717] hover:text-[#fafaf7] sm:hidden"
                >
                  <span>Use</span>
                  <ArrowUpRight className="h-3 w-3" aria-hidden="true" />
                </button>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
