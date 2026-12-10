"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { ArrowUpRight, Download, Heart, Share2, X } from "lucide-react";
import { useCreations } from "@/components/CreationsContext";

export function ArtworkLightbox() {
  const router = useRouter();
  const { lightboxItem, closeLightbox, toggleSaved, isSaved, applyComposerPreset } = useCreations();

  useEffect(() => {
    if (!lightboxItem) return;
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") {
        closeLightbox();
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [lightboxItem, closeLightbox]);

  if (!lightboxItem) return null;

  const saved = isSaved(lightboxItem.id);

  async function handleShare() {
    if (!lightboxItem) return;
    if (typeof navigator !== "undefined" && typeof navigator.share === "function") {
      try {
        await navigator.share({
          title: `${lightboxItem.styleName} — TRENDORA`,
          text: lightboxItem.samplePrompt,
          url: window.location.origin,
        });
      } catch {
        // User cancelled share sheet
      }
    }
  }

  function handleUseStyle() {
    if (!lightboxItem) return;
    applyComposerPreset({
      prompt: lightboxItem.samplePrompt,
      formatKey: lightboxItem.recommendedFormatKey,
      styleId: lightboxItem.id,
      styleName: lightboxItem.styleName,
    });
    closeLightbox();
    if (window.location.pathname !== "/") {
      router.push("/#create-composer");
    } else {
      const target = document.getElementById("create-composer");
      target?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`${lightboxItem.styleName} artwork preview`}
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#171717]/88 p-4 sm:p-8"
      onClick={closeLightbox}
    >
      <div
        className="relative grid max-h-[92vh] w-full max-w-4xl overflow-hidden rounded-2xl bg-[#fafaf7] text-[#171717] md:grid-cols-[1.15fr_0.85fr]"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          onClick={closeLightbox}
          aria-label="Close artwork preview"
          className="absolute top-3 right-3 z-10 inline-flex h-10 w-10 items-center justify-center rounded-full bg-white/90 text-[#171717] transition-colors hover:bg-white"
        >
          <X className="h-5 w-5" aria-hidden="true" />
        </button>

        {/* Left: Full Artwork */}
        <div className="flex max-h-[60vh] items-center justify-center bg-[#1e1d1b] p-4 md:max-h-[92vh] md:p-6">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={lightboxItem.imageSrc}
            alt={`${lightboxItem.styleName} — ${lightboxItem.category}`}
            className="max-h-[54vh] w-auto rounded-lg object-contain md:max-h-[82vh]"
          />
        </div>

        {/* Right: Art Direction Details & Actions */}
        <div className="flex flex-col justify-between p-6 sm:p-8">
          <div>
            <span
              className="inline-block rounded-md px-2.5 py-1 text-xs font-semibold text-[#171717]"
              style={{ backgroundColor: lightboxItem.accentHex === "#3455DB" ? "#DDD6FE" : lightboxItem.accentHex }}
            >
              {lightboxItem.category}
            </span>
            <h2 className="font-display mt-3 text-2xl font-bold tracking-tight text-[#171717] sm:text-3xl">
              {lightboxItem.styleName}
            </h2>
            <p className="mt-2.5 text-sm leading-relaxed text-[#5c5852]">
              {lightboxItem.moodNote}
            </p>

            <div className="mt-6 rounded-xl bg-[#f2efe9] p-4">
              <p className="font-ui text-xs font-semibold text-[#5c5852]">Starter prompt</p>
              <p className="mt-1.5 text-sm font-medium text-[#171717]">
                {lightboxItem.samplePrompt}
              </p>
            </div>
          </div>

          <div className="mt-6 flex flex-col gap-2.5 pt-4">
            <button
              type="button"
              onClick={handleUseStyle}
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#171717] px-5 py-3 text-sm font-semibold text-[#fafaf7] transition-colors hover:bg-[#3455DB]"
            >
              <span>Use this style</span>
              <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
            </button>

            <div className="grid grid-cols-3 gap-2">
              <button
                type="button"
                onClick={() => toggleSaved(lightboxItem.id)}
                className={`inline-flex items-center justify-center gap-1.5 rounded-xl border px-3 py-2.5 text-xs font-semibold transition-colors ${
                  saved
                    ? "border-[#FF765F] bg-[#FF765F]/15 text-[#171717]"
                    : "border-[#e6e2d8] bg-white text-[#171717] hover:border-[#171717]"
                }`}
              >
                <Heart
                  className={`h-4 w-4 ${saved ? "fill-[#FF765F] text-[#FF765F]" : ""}`}
                  aria-hidden="true"
                />
                <span>{saved ? "Saved" : "Save"}</span>
              </button>

              <a
                href={lightboxItem.imageSrc}
                download={`${lightboxItem.id}.jpg`}
                className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-white px-3 py-2.5 text-xs font-semibold text-[#171717] transition-colors hover:border-[#171717]"
              >
                <Download className="h-4 w-4" aria-hidden="true" />
                <span>Download</span>
              </a>

              <button
                type="button"
                onClick={handleShare}
                className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-white px-3 py-2.5 text-xs font-semibold text-[#171717] transition-colors hover:border-[#171717]"
              >
                <Share2 className="h-4 w-4" aria-hidden="true" />
                <span>Share</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
