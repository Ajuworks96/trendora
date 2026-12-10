"use client";

import { useRouter } from "next/navigation";
import { ArrowUpRight } from "lucide-react";
import { useCreations } from "@/components/CreationsContext";
import { MOMENT_COLLECTIONS, type MomentCollection } from "@/data/curatedCreatives";

export function MomentsSection() {
  const router = useRouter();
  const { applyComposerPreset } = useCreations();

  function handleSelectMoment(moment: MomentCollection) {
    applyComposerPreset({
      prompt: moment.prompt,
      formatKey: moment.suggestedFormatKey,
      styleId: moment.suggestedStyleId,
      styleName: moment.title,
    });
    if (window.location.pathname !== "/") {
      router.push("/#create-composer");
    } else {
      const target = document.getElementById("create-composer");
      target?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  return (
    <section className="mx-auto max-w-[1320px] px-4 py-14 sm:px-6 sm:py-20 lg:px-8">
      <div className="max-w-xl">
        <h2 className="font-display text-3xl font-bold tracking-[-0.03em] text-[#171717] sm:text-4xl">
          Create for every moment
        </h2>
        <p className="font-ui mt-2 text-sm text-[#5c5852] sm:text-base">
          Pick a mood or occasion to start with an art-directed prompt and layout direction.
        </p>
      </div>

      {/* Balanced Asymmetrical Editorial Grid (12-column math across mobile/tablet/desktop) */}
      <div className="mt-8 grid grid-cols-2 gap-4 sm:gap-5 md:grid-cols-4 lg:grid-cols-6">
        {MOMENT_COLLECTIONS.map((moment, idx) => {
          const isFeatured = idx === 0 || idx === 7;
          return (
            <button
              key={moment.id}
              type="button"
              onClick={() => handleSelectMoment(moment)}
              className={`group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-[#e6e2d8] bg-white text-left transition-all duration-300 hover:-translate-y-0.5 hover:border-[#171717] ${
                isFeatured ? "col-span-2 md:col-span-2 lg:col-span-2" : "col-span-1"
              }`}
            >
              <div
                className={`relative w-full overflow-hidden ${
                  isFeatured ? "h-56 sm:h-64" : "h-52 sm:h-60"
                }`}
                style={{ backgroundColor: moment.accentBg }}
              >
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={moment.imageSrc}
                  alt={moment.title}
                  loading="lazy"
                  className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-[1.04]"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-[#171717]/80 via-[#171717]/15 to-transparent" />
                <span className="absolute top-3 right-3 inline-flex h-8 w-8 items-center justify-center rounded-full bg-white/90 text-[#171717] opacity-90 transition-transform group-hover:scale-105">
                  <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
                </span>
                <div className="absolute inset-x-4 bottom-4 text-[#fafaf7]">
                  <h3 className="font-display text-base font-bold leading-snug sm:text-lg">
                    {moment.title}
                  </h3>
                  <p className="font-ui mt-0.5 line-clamp-1 text-xs text-white/80">
                    {moment.tagline}
                  </p>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
}
