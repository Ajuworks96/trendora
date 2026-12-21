"use client";

import { useRef, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowUpRight,
  Download,
  Expand,
  Heart,
  ImagePlus,
  Layers,
  Lock,
  Palette,
  RefreshCw,
  Share2,
  SlidersHorizontal,
  Type,
} from "lucide-react";
import { useCreations } from "@/components/CreationsContext";
import { CURATED_CREATIVES } from "@/data/curatedCreatives";
import { analyzeCreativePrompt } from "@/lib/api";
import type { CreativeSpecification, OutputFormatSpec } from "@/types/system";

interface ResultsWorkspaceProps {
  formats: OutputFormatSpec[];
  showWorkspaceFirst: boolean;
}

const STRATEGY_LABELS: Record<CreativeSpecification["variation_strategy"], string> = {
  editorial_clarity: "Editorial Clarity",
  visual_storyteller: "Visual Storyteller",
  bold_poster: "Bold Poster",
};

export function ResultsWorkspace({ formats, showWorkspaceFirst }: ResultsWorkspaceProps) {
  const {
    draft,
    setPrompt,
    setFormatKey,
    setPhoto,
    setSelectedStyle,
    savedIds,
    toggleSaved,
    openLightbox,
    applyComposerPreset,
    intelligenceResult,
    setIntelligenceResult,
  } = useCreations();

  const [activeVariationSlot, setActiveVariationSlot] = useState<1 | 2 | 3>(1);
  const [editingText, setEditingText] = useState(false);
  const [resizeOpen, setResizeOpen] = useState(false);
  const [styleOpen, setStyleOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [fullscreenDraftOpen, setFullscreenDraftOpen] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const replacePhotoRef = useRef<HTMLInputElement>(null);

  const resolvedFormatKey = intelligenceResult?.brief.output_format ?? draft.formatKey;
  const activeFormat = formats.find((fmt) => fmt.key === resolvedFormatKey) ?? formats[0];
  const savedItems = CURATED_CREATIVES.filter((item) => savedIds.includes(item.id));
  const selectedStyleItem = CURATED_CREATIVES.find((item) => item.id === draft.styleId) ?? null;

  const activeSpec: CreativeSpecification | null =
    intelligenceResult?.variations.find((v) => v.variation_index === activeVariationSlot) ??
    intelligenceResult?.variations[0] ??
    null;

  const hasActiveDraft =
    Boolean(intelligenceResult) ||
    Boolean(draft.prompt.trim()) ||
    Boolean(draft.photoPreviewUrl) ||
    Boolean(draft.referencePreviewUrl) ||
    showWorkspaceFirst;

  async function refreshIntelligence(overrides?: {
    prompt?: string;
    formatKey?: string;
    styleId?: string | null;
    hasPhoto?: boolean;
  }) {
    const promptText =
      (overrides?.prompt ?? draft.prompt).trim() ||
      "Create a polished social media creative using my uploaded photo";
    setIsRefreshing(true);
    setStatusMessage(null);
    const { data, error } = await analyzeCreativePrompt({
      prompt: promptText,
      format_key: overrides?.formatKey ?? (draft.formatKey || "auto"),
      style_id: overrides?.styleId !== undefined ? overrides.styleId : draft.styleId,
      has_user_photo: overrides?.hasPhoto ?? Boolean(draft.photoPreviewUrl),
      has_reference_design: Boolean(draft.referencePreviewUrl),
      preserve_face: true,
    });
    setIsRefreshing(false);
    if (error) {
      setStatusMessage(error);
      return;
    }
    if (data) {
      setIntelligenceResult(data);
    }
  }

  function handleReplacePhoto(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setStatusMessage("Please pick a PNG, JPEG, or WebP photograph.");
      return;
    }
    const reader = new FileReader();
    reader.onload = async () => {
      if (typeof reader.result === "string") {
        setPhoto(reader.result, file.name);
        await refreshIntelligence({ hasPhoto: true });
        setStatusMessage("Photo updated and face-safe creative specifications refreshed.");
      }
    };
    reader.readAsDataURL(file);
  }

  async function handleShareSaved(item: (typeof CURATED_CREATIVES)[number]) {
    if (typeof navigator !== "undefined" && typeof navigator.share === "function") {
      try {
        await navigator.share({
          title: `${item.styleName} — TRENDORA`,
          text: item.samplePrompt,
          url: window.location.href,
        });
      } catch {
        // Cancelled
      }
    }
  }

  const ratioStyle = (() => {
    if (!activeFormat) return "aspect-[9/16] max-h-[540px]";
    if (activeFormat.width === activeFormat.height) return "aspect-square max-h-[460px]";
    if (activeFormat.width > activeFormat.height) return "aspect-video max-w-[540px] w-full";
    if (activeFormat.height / activeFormat.width < 1.4) return "aspect-[4/5] max-h-[520px]";
    return "aspect-[9/16] max-h-[560px]";
  })();

  return (
    <div className="mx-auto max-w-[1320px] px-4 py-8 sm:px-6 sm:py-12 lg:px-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 font-ui text-xs font-semibold text-[#5c5852] hover:text-[#171717]"
          >
            <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Back to Create</span>
          </Link>
          <h1 className="font-display mt-2 text-3xl font-bold tracking-[-0.03em] text-[#171717] sm:text-4xl">
            {hasActiveDraft ? "Creative Studio" : "My Creations"}
          </h1>
        </div>
      </div>

      {/* Studio Presentation Workspace */}
      {hasActiveDraft ? (
        <section className="mt-8 rounded-3xl border border-[#e6e2d8] bg-white p-5 sm:p-8">
          {/* Top Variation Tabs + Format Info */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#f2efe9] pb-4">
            <div className="flex flex-wrap items-center gap-2" role="tablist" aria-label="Creative variations">
              {([1, 2, 3] as const).map((slot) => {
                const active = activeVariationSlot === slot;
                const specForSlot = intelligenceResult?.variations.find(
                  (v) => v.variation_index === slot
                );
                return (
                  <button
                    key={slot}
                    type="button"
                    role="tab"
                    aria-selected={active}
                    onClick={() => setActiveVariationSlot(slot)}
                    className={`rounded-xl px-4 py-2 font-ui text-xs font-semibold transition-colors sm:text-sm ${
                      active
                        ? "bg-[#171717] text-[#fafaf7]"
                        : "bg-[#f2efe9] text-[#5c5852] hover:text-[#171717]"
                    }`}
                  >
                    {specForSlot
                      ? `0${slot} • ${STRATEGY_LABELS[specForSlot.variation_strategy]}`
                      : `Variation 0${slot}`}
                  </button>
                );
              })}
            </div>

            <div className="flex flex-wrap items-center gap-2 text-xs text-[#5c5852]">
              {intelligenceResult?.brief.text_lock.enabled ? (
                <span className="inline-flex items-center gap-1 rounded-lg bg-[#DDD6FE] px-2.5 py-1 font-semibold text-[#171717]">
                  <Lock className="h-3 w-3" aria-hidden="true" />
                  <span>Exact text preserved</span>
                </span>
              ) : null}
              <span className="rounded-lg bg-[#F6DF85] px-2.5 py-1 font-semibold text-[#171717]">
                {activeFormat?.label ?? "Instagram Story"} • {activeFormat?.width ?? 1080}×
                {activeFormat?.height ?? 1920}
              </span>
            </div>
          </div>

          {/* Focal Stage: Live Creative Director Specification Preview */}
          <div className="mt-8 flex flex-col items-center">
            {activeSpec ? (
              <div
                className={`relative flex w-full max-w-[360px] flex-col justify-between overflow-hidden rounded-2xl border border-[#e6e2d8] p-6 shadow-sm transition-colors duration-300 sm:max-w-[400px] ${ratioStyle}`}
                style={{
                  backgroundColor: activeSpec.colors.background_hex,
                  color: activeSpec.colors.text_primary_hex,
                }}
              >
                {/* Eyebrow & Variation Tag */}
                <div className="relative z-10 flex items-center justify-between gap-2">
                  {activeSpec.copy.eyebrow ? (
                    <span
                      className="rounded-md px-2.5 py-1 font-display text-[11px] font-bold tracking-[0.14em] uppercase"
                      style={{
                        backgroundColor: activeSpec.colors.accent_hex,
                        color:
                          activeSpec.colors.accent_hex.toLowerCase() === "#3455db"
                            ? "#FAFAF7"
                            : "#171717",
                      }}
                    >
                      {activeSpec.copy.eyebrow}
                    </span>
                  ) : (
                    <span />
                  )}
                  <button
                    type="button"
                    onClick={() => setFullscreenDraftOpen(true)}
                    aria-label="Open full-screen preview"
                    className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-white/90 text-[#171717] shadow-xs hover:bg-white"
                  >
                    <Expand className="h-4 w-4" aria-hidden="true" />
                  </button>
                </div>

                {/* Uploaded Photo Preview (Face Preserved) */}
                {draft.photoPreviewUrl ? (
                  <div
                    className={`relative z-10 my-4 overflow-hidden border border-black/10 ${
                      activeSpec.hierarchy.composition_type === "arched_portrait_frame"
                        ? "rounded-t-full rounded-b-xl"
                        : "rounded-xl"
                    }`}
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={draft.photoPreviewUrl}
                      alt="Your uploaded photograph"
                      className="max-h-[210px] w-full object-cover"
                    />
                  </div>
                ) : null}

                {/* Creative Director Headline & Supporting Text in Real Bundled Font */}
                <div
                  className="relative z-10 my-auto py-3"
                  style={{ textAlign: activeSpec.typography.alignment }}
                >
                  <h2
                    className="font-bold tracking-tight"
                    style={{
                      fontFamily: `"${activeSpec.typography.display_font}", "${activeSpec.typography.latin_companion}", sans-serif`,
                      fontSize: activeSpec.language === "ml" || activeSpec.language === "mixed" ? "1.85rem" : "2rem",
                      lineHeight: activeSpec.typography.line_height_display,
                      color: activeSpec.colors.text_primary_hex,
                    }}
                  >
                    {activeSpec.copy.headline}
                  </h2>

                  {activeSpec.copy.supporting_text ? (
                    <p
                      className="mt-3 text-sm"
                      style={{
                        fontFamily: `"${activeSpec.typography.body_font}", "${activeSpec.typography.latin_companion}", sans-serif`,
                        lineHeight: activeSpec.typography.line_height_body,
                        color: activeSpec.colors.text_secondary_hex,
                      }}
                    >
                      {activeSpec.copy.supporting_text}
                    </p>
                  ) : null}
                </div>

                {/* Footer Badge & Typography Note */}
                <div className="relative z-10 flex items-center justify-between gap-2 border-t border-current/15 pt-3 text-xs">
                  <span className="truncate font-semibold">
                    {activeSpec.copy.footer_badge ?? activeSpec.colors.palette_name}
                  </span>
                  <span className="shrink-0 opacity-75">
                    {activeSpec.typography.display_font} + {activeSpec.typography.body_font}
                  </span>
                </div>
              </div>
            ) : (
              <div
                className={`relative flex w-full max-w-[340px] flex-col justify-between overflow-hidden rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-5 shadow-sm sm:max-w-[380px] ${ratioStyle}`}
              >
                <div className="flex items-center justify-between text-xs text-[#5c5852]">
                  <span className="font-semibold text-[#171717]">
                    {draft.styleName ?? selectedStyleItem?.styleName ?? "Custom Creative"}
                  </span>
                  <span>0{activeVariationSlot} / 03</span>
                </div>
                <div className="my-auto py-6 text-center">
                  <p className="font-display text-lg font-semibold text-[#171717]">
                    Ready to compose your idea
                  </p>
                  <p className="mt-2 font-ui text-xs leading-relaxed text-[#5c5852]">
                    Tap Regenerate below or enter a prompt on Create to run Creative Intelligence.
                  </p>
                </div>
              </div>
            )}

            {/* Art Direction Rationale Note */}
            {activeSpec ? (
              <div className="mt-4 max-w-xl text-center">
                <p className="font-ui text-xs leading-relaxed text-[#5c5852]">
                  <strong className="text-[#171717]">Creative direction:</strong>{" "}
                  {activeSpec.design_rationale}
                </p>
                <p className="mt-1 font-ui text-[11px] text-[#8b867d]">
                  Live typography &amp; copy blueprint from Engine 01–02. Full high-resolution PNG/JPEG
                  render &amp; layout export activates in Milestones 03–04.
                </p>
              </div>
            ) : null}

            {/* Minimal Studio Action Toolbar */}
            <div className="mt-6 flex w-full max-w-2xl flex-wrap items-center justify-center gap-2.5">
              <button
                type="button"
                onClick={() => setEditingText((prev) => !prev)}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717]"
              >
                <Type className="h-4 w-4" aria-hidden="true" />
                <span>Edit text</span>
              </button>

              <input
                ref={replacePhotoRef}
                type="file"
                accept="image/png,image/jpeg,image/webp"
                className="hidden"
                onChange={handleReplacePhoto}
              />
              <button
                type="button"
                onClick={() => replacePhotoRef.current?.click()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717]"
              >
                <ImagePlus className="h-4 w-4 text-[#FF765F]" aria-hidden="true" />
                <span>Replace photo</span>
              </button>

              <button
                type="button"
                onClick={() => {
                  setStyleOpen((prev) => !prev);
                  setResizeOpen(false);
                }}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717]"
              >
                <Palette className="h-4 w-4 text-[#3455DB]" aria-hidden="true" />
                <span>Try another style</span>
              </button>

              <button
                type="button"
                onClick={() => {
                  setResizeOpen((prev) => !prev);
                  setStyleOpen(false);
                }}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717]"
              >
                <SlidersHorizontal className="h-4 w-4" aria-hidden="true" />
                <span>Resize</span>
              </button>

              <button
                type="button"
                disabled={isRefreshing}
                onClick={() => refreshIntelligence()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717] disabled:opacity-60"
              >
                <RefreshCw className={`h-4 w-4 ${isRefreshing ? "animate-spin" : ""}`} aria-hidden="true" />
                <span>{isRefreshing ? "Updating..." : "Regenerate"}</span>
              </button>

              <button
                type="button"
                onClick={() =>
                  setStatusMessage(
                    "High-resolution 1080px PNG & JPEG export activates once Playwright rendering (Milestone 04) is wired. Curated artworks below can be downloaded right now."
                  )
                }
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#171717] px-4 py-2.5 text-xs font-semibold text-[#fafaf7] transition-colors hover:bg-[#3455DB]"
              >
                <Download className="h-4 w-4" aria-hidden="true" />
                <span>Download</span>
              </button>
            </div>

            {editingText ? (
              <div className="mt-4 w-full max-w-xl rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-4">
                <label htmlFor="workspace-edit-text" className="block font-ui text-xs font-semibold text-[#171717]">
                  Edit prompt or exact quoted copy (English, മലയാളം, or Manglish)
                </label>
                <textarea
                  id="workspace-edit-text"
                  rows={2}
                  value={draft.prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  className="mt-2 w-full rounded-xl border border-[#e6e2d8] bg-white p-3 text-sm text-[#171717] focus:border-[#171717] focus:outline-none"
                />
                <div className="mt-2 flex justify-end">
                  <button
                    type="button"
                    onClick={async () => {
                      await refreshIntelligence({ prompt: draft.prompt });
                      setEditingText(false);
                    }}
                    className="rounded-lg bg-[#171717] px-3.5 py-1.5 text-xs font-semibold text-[#fafaf7]"
                  >
                    Apply text
                  </button>
                </div>
              </div>
            ) : null}

            {resizeOpen ? (
              <div className="mt-4 flex w-full max-w-xl flex-wrap justify-center gap-2 rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-4">
                {formats.map((fmt) => (
                  <button
                    key={fmt.key}
                    type="button"
                    onClick={async () => {
                      setFormatKey(fmt.key);
                      setResizeOpen(false);
                      await refreshIntelligence({ formatKey: fmt.key });
                    }}
                    className={`rounded-xl border px-3 py-2 text-xs font-semibold ${
                      fmt.key === draft.formatKey
                        ? "border-[#171717] bg-[#171717] text-[#fafaf7]"
                        : "border-[#e6e2d8] bg-white text-[#171717]"
                    }`}
                  >
                    {fmt.label} ({fmt.width}×{fmt.height})
                  </button>
                ))}
              </div>
            ) : null}

            {styleOpen ? (
              <div className="mt-4 grid w-full max-w-2xl grid-cols-2 gap-2.5 rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-4 sm:grid-cols-4">
                {CURATED_CREATIVES.slice(0, 8).map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={async () => {
                      setSelectedStyle(item.id, item.styleName);
                      setStyleOpen(false);
                      await refreshIntelligence({ styleId: item.category.toLowerCase().replace(/\s+/g, "_") });
                    }}
                    className={`overflow-hidden rounded-xl border p-1.5 text-left transition-colors ${
                      draft.styleId === item.id
                        ? "border-[#171717] bg-[#171717] text-[#fafaf7]"
                        : "border-[#e6e2d8] bg-white text-[#171717]"
                    }`}
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={item.imageSrc}
                      alt={item.styleName}
                      className="aspect-[4/5] w-full rounded-lg object-cover"
                    />
                    <span className="mt-1.5 block truncate px-1 text-[11px] font-semibold">
                      {item.styleName}
                    </span>
                  </button>
                ))}
              </div>
            ) : null}

            {statusMessage ? (
              <p
                role="status"
                className="mt-4 max-w-xl rounded-xl bg-[#f2efe9] px-4 py-3 text-center text-xs font-medium text-[#171717]"
              >
                {statusMessage}
              </p>
            ) : null}
          </div>
        </section>
      ) : null}

      {/* Saved Styles & Creations Collection */}
      <section className="mt-12">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-display text-2xl font-bold tracking-[-0.02em] text-[#171717]">
              Saved inspirations
            </h2>
            <p className="font-ui mt-1 text-sm text-[#5c5852]">
              {savedItems.length > 0
                ? "Tap any saved creative to preview full-screen, download, or share to Instagram & WhatsApp."
                : "Heart any style from Trending or Explore to keep your favourites ready here."}
            </p>
          </div>
          <Link
            href="/trending"
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-white px-4 py-2 text-xs font-semibold text-[#171717] hover:border-[#171717]"
          >
            <Layers className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Browse trending</span>
          </Link>
        </div>

        {savedItems.length > 0 ? (
          <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
            {savedItems.map((item) => (
              <article
                key={item.id}
                className="overflow-hidden rounded-2xl border border-[#e6e2d8] bg-white"
              >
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
                  className="relative cursor-pointer bg-[#f2efe9]"
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={item.imageSrc}
                    alt={item.styleName}
                    className="aspect-[4/5] w-full object-cover"
                  />
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleSaved(item.id);
                    }}
                    aria-label={`Remove ${item.styleName}`}
                    className="absolute top-3 right-3 inline-flex h-8 w-8 items-center justify-center rounded-full bg-[#FF765F] text-white"
                  >
                    <Heart className="h-4 w-4 fill-white" aria-hidden="true" />
                  </button>
                </div>

                <div className="p-3">
                  <h3 className="font-display truncate text-sm font-semibold text-[#171717]">
                    {item.styleName}
                  </h3>
                  <p className="text-xs text-[#5c5852]">{item.category}</p>
                  <div className="mt-3 flex items-center gap-1.5">
                    <a
                      href={item.imageSrc}
                      download={`${item.id}.jpg`}
                      className="inline-flex flex-1 items-center justify-center gap-1 rounded-lg bg-[#171717] px-2.5 py-1.5 text-[11px] font-semibold text-[#fafaf7]"
                    >
                      <Download className="h-3 w-3" aria-hidden="true" />
                      <span>Save</span>
                    </a>
                    <button
                      type="button"
                      onClick={() => handleShareSaved(item)}
                      aria-label={`Share ${item.styleName}`}
                      className="inline-flex items-center justify-center rounded-lg border border-[#e6e2d8] p-1.5 text-[#171717]"
                    >
                      <Share2 className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                    <Link
                      href="/#create-composer"
                      onClick={() =>
                        applyComposerPreset({
                          prompt: item.samplePrompt,
                          formatKey: item.recommendedFormatKey,
                          styleId: item.id,
                          styleName: item.styleName,
                        })
                      }
                      aria-label={`Use ${item.styleName}`}
                      className="inline-flex items-center justify-center rounded-lg border border-[#e6e2d8] p-1.5 text-[#171717]"
                    >
                      <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
                  </div>
                </div>
              </article>
            ))}
          </div>
        ) : (
          <div className="mt-6 rounded-2xl border border-dashed border-[#dbd5c9] bg-white p-10 text-center">
            <p className="font-display text-lg font-semibold text-[#171717]">
              Nothing saved yet
            </p>
            <p className="mx-auto mt-1.5 max-w-md font-ui text-sm text-[#5c5852]">
              Explore curated Malayalam posters, magazine covers, and minimalist stories to save your
              favourites for quick reuse.
            </p>
            <Link
              href="/explore"
              className="mt-5 inline-flex items-center gap-2 rounded-xl bg-[#171717] px-5 py-2.5 text-sm font-semibold text-[#fafaf7]"
            >
              <span>Explore styles</span>
              <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </div>
        )}
      </section>

      {/* Fullscreen Stage Modal */}
      {fullscreenDraftOpen ? (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Full-screen studio stage"
          onClick={() => setFullscreenDraftOpen(false)}
          className="fixed inset-0 z-50 flex items-center justify-center bg-[#171717]/90 p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-md rounded-2xl p-6"
            style={{
              backgroundColor: activeSpec?.colors.background_hex ?? "#fafaf7",
              color: activeSpec?.colors.text_primary_hex ?? "#171717",
            }}
          >
            <div className="flex items-center justify-between">
              <span className="font-display text-sm font-bold">
                {activeFormat?.label} ({activeFormat?.width}×{activeFormat?.height})
              </span>
              <button
                type="button"
                onClick={() => setFullscreenDraftOpen(false)}
                className="rounded-lg bg-[#171717] px-3 py-1 text-xs font-semibold text-[#fafaf7]"
              >
                Close
              </button>
            </div>
            {draft.photoPreviewUrl ? (
              /* eslint-disable-next-line @next/next/no-img-element */
              <img
                src={draft.photoPreviewUrl}
                alt="Uploaded photograph fullscreen preview"
                className="mt-4 max-h-[55vh] w-full rounded-xl object-contain"
              />
            ) : null}
            <h3
              className="mt-4 text-2xl font-bold"
              style={{
                fontFamily: activeSpec
                  ? `"${activeSpec.typography.display_font}", "${activeSpec.typography.latin_companion}", sans-serif`
                  : undefined,
                lineHeight: activeSpec?.typography.line_height_display ?? 1.4,
              }}
            >
              {activeSpec?.copy.headline ?? draft.prompt}
            </h3>
            {activeSpec?.copy.supporting_text ? (
              <p className="mt-2 text-sm opacity-85">{activeSpec.copy.supporting_text}</p>
            ) : null}
          </div>
        </div>
      ) : null}
    </div>
  );
}
