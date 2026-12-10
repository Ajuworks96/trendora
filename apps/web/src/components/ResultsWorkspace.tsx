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
  Palette,
  RefreshCw,
  Share2,
  SlidersHorizontal,
  Type,
} from "lucide-react";
import { useCreations } from "@/components/CreationsContext";
import { CURATED_CREATIVES } from "@/data/curatedCreatives";
import type { OutputFormatSpec } from "@/types/system";

interface ResultsWorkspaceProps {
  formats: OutputFormatSpec[];
  showWorkspaceFirst: boolean;
}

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
  } = useCreations();

  const [activeVariationSlot, setActiveVariationSlot] = useState<1 | 2 | 3>(1);
  const [editingText, setEditingText] = useState(false);
  const [resizeOpen, setResizeOpen] = useState(false);
  const [styleOpen, setStyleOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [fullscreenDraftOpen, setFullscreenDraftOpen] = useState(false);

  const replacePhotoRef = useRef<HTMLInputElement>(null);

  const activeFormat = formats.find((fmt) => fmt.key === draft.formatKey) ?? formats[0];
  const savedItems = CURATED_CREATIVES.filter((item) => savedIds.includes(item.id));
  const selectedStyleItem = CURATED_CREATIVES.find((item) => item.id === draft.styleId) ?? null;

  const hasActiveDraft =
    Boolean(draft.prompt.trim()) ||
    Boolean(draft.photoPreviewUrl) ||
    Boolean(draft.referencePreviewUrl) ||
    showWorkspaceFirst;

  function handleReplacePhoto(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setStatusMessage("Please pick a PNG, JPEG, or WebP photograph.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") {
        setPhoto(reader.result, file.name);
        setStatusMessage("Photo updated in your creative workspace.");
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
    if (!activeFormat) return "aspect-[9/16] max-h-[520px]";
    if (activeFormat.width === activeFormat.height) return "aspect-square max-h-[460px]";
    if (activeFormat.width > activeFormat.height) return "aspect-video max-w-[540px] w-full";
    if (activeFormat.height / activeFormat.width < 1.4) return "aspect-[4/5] max-h-[500px]";
    return "aspect-[9/16] max-h-[520px]";
  })();

  return (
    <div className="mx-auto max-w-[1320px] px-4 py-8 sm:px-6 sm:py-12 lg:px-8">
      {/* Header Row */}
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
          {/* Top Variation Tabs */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#f2efe9] pb-4">
            <div className="flex items-center gap-2" role="tablist" aria-label="Creative variations">
              {([1, 2, 3] as const).map((slot) => {
                const active = activeVariationSlot === slot;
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
                    Variation 0{slot}
                  </button>
                );
              })}
            </div>

            <div className="flex items-center gap-2 text-xs text-[#5c5852]">
              <span className="rounded-lg bg-[#F6DF85] px-2.5 py-1 font-semibold text-[#171717]">
                {activeFormat?.label ?? "Instagram Story"} • {activeFormat?.width ?? 1080}×
                {activeFormat?.height ?? 1920}
              </span>
            </div>
          </div>

          {/* Focal Stage: Clean Presentation Canvas */}
          <div className="mt-8 flex flex-col items-center">
            <div
              className={`relative flex w-full max-w-[340px] flex-col justify-between overflow-hidden rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-5 shadow-sm sm:max-w-[380px] ${ratioStyle}`}
            >
              <div className="flex items-center justify-between text-xs text-[#5c5852]">
                <span className="font-semibold text-[#171717]">
                  {draft.styleName ?? selectedStyleItem?.styleName ?? "Custom Creative"}
                </span>
                <span>0{activeVariationSlot} / 03</span>
              </div>

              {/* Real Uploaded Photo or Reference Preview (never fake AI pixels) */}
              {draft.photoPreviewUrl || draft.referencePreviewUrl ? (
                <div className="my-3 grid flex-1 gap-2 overflow-hidden">
                  {draft.photoPreviewUrl ? (
                    <div className="relative overflow-hidden rounded-xl border border-[#e6e2d8]">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        src={draft.photoPreviewUrl}
                        alt="Your uploaded photograph"
                        className="h-full max-h-[260px] w-full object-cover"
                      />
                    </div>
                  ) : null}
                  {draft.referencePreviewUrl ? (
                    <div className="flex items-center gap-2 rounded-xl border border-[#e6e2d8] bg-white p-2">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        src={draft.referencePreviewUrl}
                        alt="Reference design uploaded"
                        className="h-12 w-10 rounded object-cover"
                      />
                      <span className="text-xs font-medium text-[#171717]">
                        Reference attached: {draft.referenceName ?? "Design"}
                      </span>
                    </div>
                  ) : null}
                </div>
              ) : (
                <div className="my-auto py-6 text-center">
                  <p className="font-display text-lg font-semibold text-[#171717]">
                    Ready to compose your idea
                  </p>
                  <p className="mt-2 font-ui text-xs leading-relaxed text-[#5c5852]">
                    Your creative brief and target format are staged here. Automatic 3-variation
                    rendering is scheduled for the upcoming creative engine release—no placeholder
                    artwork is fabricated.
                  </p>
                </div>
              )}

              {/* Prompt Summary on Stage */}
              <div className="rounded-xl border border-[#e6e2d8] bg-white p-3">
                <p className="font-ui line-clamp-3 text-xs font-medium text-[#171717]">
                  {draft.prompt.trim() || "No prompt text entered yet — tap Edit text to write one."}
                </p>
              </div>

              <button
                type="button"
                onClick={() => setFullscreenDraftOpen(true)}
                aria-label="Open full-screen preview"
                className="absolute top-3 right-3 inline-flex h-8 w-8 items-center justify-center rounded-full bg-white/90 text-[#171717] shadow-xs hover:bg-white"
              >
                <Expand className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>

            {/* Minimal Studio Action Toolbar (Desktop & Mobile Friendly) */}
            <div className="mt-7 flex w-full max-w-2xl flex-wrap items-center justify-center gap-2.5">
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
                onClick={() =>
                  setStatusMessage(
                    "Regeneration activates once the Creative Intelligence and Rendering engines ship in the next milestone."
                  )
                }
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717]"
              >
                <RefreshCw className="h-4 w-4" aria-hidden="true" />
                <span>Regenerate</span>
              </button>

              <button
                type="button"
                onClick={() =>
                  setStatusMessage(
                    "High-resolution PNG & JPEG export enables as soon as an artwork is rendered by the engine. You can download any curated gallery artwork below right now."
                  )
                }
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#171717] px-4 py-2.5 text-xs font-semibold text-[#fafaf7] transition-colors hover:bg-[#3455DB]"
              >
                <Download className="h-4 w-4" aria-hidden="true" />
                <span>Download</span>
              </button>
            </div>

            {/* Inline Drawers for Minimal Editing */}
            {editingText ? (
              <div className="mt-4 w-full max-w-xl rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-4">
                <label htmlFor="workspace-edit-text" className="block font-ui text-xs font-semibold text-[#171717]">
                  Edit your creative text (English, മലയാളം, or Manglish)
                </label>
                <textarea
                  id="workspace-edit-text"
                  rows={2}
                  value={draft.prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  className="mt-2 w-full rounded-xl border border-[#e6e2d8] bg-white p-3 text-sm text-[#171717] focus:border-[#171717] focus:outline-none"
                />
              </div>
            ) : null}

            {resizeOpen ? (
              <div className="mt-4 flex w-full max-w-xl flex-wrap justify-center gap-2 rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-4">
                {formats.map((fmt) => (
                  <button
                    key={fmt.key}
                    type="button"
                    onClick={() => {
                      setFormatKey(fmt.key);
                      setResizeOpen(false);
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
                    onClick={() => {
                      setSelectedStyle(item.id, item.styleName);
                      setStyleOpen(false);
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
            className="w-full max-w-md rounded-2xl bg-[#fafaf7] p-6 text-[#171717]"
          >
            <div className="flex items-center justify-between">
              <span className="font-display text-base font-bold">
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
                className="mt-4 max-h-[65vh] w-full rounded-xl object-contain"
              />
            ) : null}
            <p className="mt-4 rounded-xl bg-white p-4 text-sm font-medium text-[#171717]">
              {draft.prompt || "Empty creative prompt"}
            </p>
          </div>
        </div>
      ) : null}
    </div>
  );
}
