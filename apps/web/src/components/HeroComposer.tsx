"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  ChevronDown,
  ImagePlus,
  Layers,
  Shuffle,
  X,
} from "lucide-react";
import { useCreations } from "@/components/CreationsContext";
import { CURATED_CREATIVES, SURPRISE_PROMPTS } from "@/data/curatedCreatives";
import { composeCreatives, uploadCreativeAsset } from "@/lib/api";
import type { OutputFormatSpec } from "@/types/system";

interface HeroComposerProps {
  formats: OutputFormatSpec[];
}

const ROTATING_PLACEHOLDERS = [
  "Make my photo look like a magazine cover.",
  "Create a Malayalam story about friendship.",
  "Design a birthday post for my best friend.",
  "Turn this product photo into a premium advertisement.",
  "Create a cinematic Instagram story.",
];

export function HeroComposer({ formats }: HeroComposerProps) {
  const router = useRouter();
  const {
    draft,
    setPrompt,
    setFormatKey,
    setSelectedStyle,
    setPhoto,
    setReference,
    applyComposerPreset,
    recentPrompts,
    recordPromptRun,
    openLightbox,
    setComposeResult,
  } = useCreations();

  const [placeholderIdx, setPlaceholderIdx] = useState(0);
  const [formatMenuOpen, setFormatMenuOpen] = useState(false);
  const [isDraggingOver, setIsDraggingOver] = useState(false);
  const [composerHint, setComposerHint] = useState<string | null>(null);
  const [surpriseCursor, setSurpriseCursor] = useState(0);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isUploadingAsset, setIsUploadingAsset] = useState(false);

  const photoInputRef = useRef<HTMLInputElement>(null);
  const referenceInputRef = useRef<HTMLInputElement>(null);
  const formatMenuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (media.matches) return;
    const timer = window.setInterval(() => {
      setPlaceholderIdx((prev) => (prev + 1) % ROTATING_PLACEHOLDERS.length);
    }, 3400);
    return () => window.clearInterval(timer);
  }, []);

  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      if (formatMenuRef.current && !formatMenuRef.current.contains(event.target as Node)) {
        setFormatMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleOutsideClick);
    return () => document.removeEventListener("mousedown", handleOutsideClick);
  }, []);

  const activeFormat =
    draft.formatKey === "auto"
      ? null
      : formats.find((item) => item.key === draft.formatKey) ?? formats[0];

  async function handleImageSelected(file: File | undefined, kind: "photo" | "reference") {
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setComposerHint("Please choose a PNG, JPEG, or WebP image.");
      return;
    }
    if (file.size > 15 * 1024 * 1024) {
      setComposerHint("Image must be under 15 MB.");
      return;
    }
    setComposerHint(null);

    const reader = new FileReader();
    reader.onload = async () => {
      const localPreview = typeof reader.result === "string" ? reader.result : null;
      if (!localPreview) return;

      if (kind === "photo") {
        setPhoto(localPreview, file.name, null, false);
      } else {
        setReference(localPreview, file.name, null, null);
      }

      setIsUploadingAsset(true);
      const { data, error, unreachable } = await uploadCreativeAsset(
        file,
        kind === "photo" ? "user_photo" : "reference_design"
      );
      setIsUploadingAsset(false);

      if (error && !unreachable) {
        if (kind === "photo") {
          setPhoto(null, null, null, false);
        } else {
          setReference(null, null, null, null);
        }
        setComposerHint(error);
        return;
      }

      if (data) {
        if (kind === "photo") {
          setPhoto(localPreview, file.name, data.asset_id, data.low_resolution_warning);
          if (data.low_resolution_warning) {
            setComposerHint("Note: This image is below 720px; smaller inset frames will preserve sharpness.");
          }
        } else {
          setReference(localPreview, file.name, data.asset_id, data.reference_analysis);
          if (data.reference_analysis) {
            setComposerHint(
              `Make It Mine analyzed reference polarity (${data.reference_analysis.brightness_polarity}) and ${data.reference_analysis.dominant_visual_zone} visual focus.`
            );
          }
        }
      }
    };
    reader.readAsDataURL(file);
  }

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDraggingOver(false);
    const droppedFile = event.dataTransfer.files?.[0];
    handleImageSelected(droppedFile, "photo");
  }

  function handleSurpriseMe() {
    const nextIdx = surpriseCursor % SURPRISE_PROMPTS.length;
    const pick = SURPRISE_PROMPTS[nextIdx];
    const matchedStyle = CURATED_CREATIVES.find((item) => item.id === pick.styleId);
    applyComposerPreset({
      prompt: pick.prompt,
      formatKey: pick.formatKey,
      styleId: pick.styleId,
      styleName: matchedStyle?.styleName ?? null,
    });
    setSurpriseCursor((prev) => prev + 1);
    setComposerHint(null);
  }

  async function handleCreate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = draft.prompt.trim();
    if (!trimmed && !draft.photoPreviewUrl && !draft.referencePreviewUrl) {
      setComposerHint("Write a quick idea or upload a photo first — or tap Surprise Me for inspiration.");
      return;
    }
    const promptForEngine =
      trimmed || "Create a polished social media creative using my uploaded photo";
    if (trimmed) {
      recordPromptRun(trimmed);
    }

    setIsAnalyzing(true);
    setComposerHint(null);
    const { data, error } = await composeCreatives({
      prompt: promptForEngine,
      format_key: draft.formatKey || "auto",
      style_id: draft.styleId,
      photo_asset_id: draft.photoAssetId,
      reference_asset_id: draft.referenceAssetId,
      has_user_photo: Boolean(draft.photoPreviewUrl || draft.photoAssetId),
      has_reference_design: Boolean(draft.referencePreviewUrl || draft.referenceAssetId),
      preserve_face: true,
    });
    setIsAnalyzing(false);

    if (error) {
      setComposerHint(error);
      return;
    }
    if (data) {
      setComposeResult(data);
    }
    router.push("/creations?view=workspace");
  }

  const leftFloatA = CURATED_CREATIVES[0];
  const leftFloatB = CURATED_CREATIVES[2];
  const rightFloatA = CURATED_CREATIVES[3];
  const rightFloatB = CURATED_CREATIVES[8];

  return (
    <section id="create-composer" className="relative overflow-hidden pt-8 pb-12 sm:pt-14 sm:pb-16">
      <div className="mx-auto max-w-[1320px] px-4 sm:px-6 lg:px-8">
        <div className="relative mx-auto max-w-4xl">
          {/* Subtle Floating Creative Previews on Large Screens (Never obstructing input) */}
          <div className="pointer-events-none hidden xl:block" aria-hidden="true">
            <button
              type="button"
              onClick={() => openLightbox(leftFloatA)}
              tabIndex={-1}
              className="pointer-events-auto absolute top-6 -left-48 w-36 -rotate-3 overflow-hidden rounded-xl border border-[#e6e2d8] bg-white p-1.5 shadow-sm transition-transform duration-300 hover:rotate-0 hover:scale-[1.03]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={leftFloatA.imageSrc}
                alt=""
                loading="lazy"
                className="aspect-[4/5] w-full rounded-lg object-cover"
              />
            </button>

            <button
              type="button"
              onClick={() => openLightbox(leftFloatB)}
              tabIndex={-1}
              className="pointer-events-auto absolute bottom-2 -left-40 w-32 rotate-2 overflow-hidden rounded-xl border border-[#e6e2d8] bg-white p-1.5 shadow-sm transition-transform duration-300 hover:rotate-0 hover:scale-[1.03]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={leftFloatB.imageSrc}
                alt=""
                loading="lazy"
                className="aspect-[4/5] w-full rounded-lg object-cover"
              />
            </button>

            <button
              type="button"
              onClick={() => openLightbox(rightFloatA)}
              tabIndex={-1}
              className="pointer-events-auto absolute top-4 -right-48 w-36 rotate-3 overflow-hidden rounded-xl border border-[#e6e2d8] bg-white p-1.5 shadow-sm transition-transform duration-300 hover:rotate-0 hover:scale-[1.03]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={rightFloatA.imageSrc}
                alt=""
                loading="lazy"
                className="aspect-[4/5] w-full rounded-lg object-cover"
              />
            </button>

            <button
              type="button"
              onClick={() => openLightbox(rightFloatB)}
              tabIndex={-1}
              className="pointer-events-auto absolute bottom-0 -right-40 w-32 -rotate-2 overflow-hidden rounded-xl border border-[#e6e2d8] bg-white p-1.5 shadow-sm transition-transform duration-300 hover:rotate-0 hover:scale-[1.03]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={rightFloatB.imageSrc}
                alt=""
                loading="lazy"
                className="aspect-[9/16] w-full rounded-lg object-cover"
              />
            </button>
          </div>

          {/* Hero Copy */}
          <div className="mx-auto max-w-2xl text-center">
            <h1 className="font-display text-4xl font-bold tracking-[-0.035em] text-[#171717] sm:text-6xl sm:leading-[1.03]">
              Good ideas deserve{" "}
              <span className="font-serif-accent font-medium italic">great designs.</span>
            </h1>
            <p className="font-ui mx-auto mt-4 max-w-xl text-base leading-relaxed text-[#5c5852] sm:text-lg">
              Turn your thoughts, photos and favourite moments into something worth sharing.
            </p>
          </div>

          {/* Interactive Creative Workspace Composer */}
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setIsDraggingOver(true);
            }}
            onDragLeave={() => setIsDraggingOver(false)}
            onDrop={handleDrop}
            className={`mt-8 rounded-2xl border bg-white p-4 transition-all sm:p-6 ${
              isDraggingOver
                ? "border-[#3455DB] ring-2 ring-[#DDD6FE]"
                : "border-[#e6e2d8] shadow-[0_14px_40px_rgba(23,23,23,0.05)]"
            }`}
          >
            <form onSubmit={handleCreate}>
              {/* Active Style / Media Attachments Strip */}
              {(draft.styleName || draft.photoPreviewUrl || draft.referencePreviewUrl) ? (
                <div className="mb-3 flex flex-wrap items-center gap-2">
                  {draft.styleName ? (
                    <span className="inline-flex items-center gap-1.5 rounded-lg bg-[#DDD6FE] px-3 py-1.5 text-xs font-semibold text-[#171717]">
                      <span>Style: {draft.styleName}</span>
                      <button
                        type="button"
                        onClick={() => setSelectedStyle(null, null)}
                        aria-label="Clear selected style"
                        className="rounded-full p-0.5 hover:bg-black/10"
                      >
                        <X className="h-3.5 w-3.5" aria-hidden="true" />
                      </button>
                    </span>
                  ) : null}

                  {draft.photoPreviewUrl ? (
                    <span className="inline-flex items-center gap-2 rounded-lg border border-[#e6e2d8] bg-[#fafaf7] py-1 pr-2 pl-1 text-xs font-medium text-[#171717]">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        src={draft.photoPreviewUrl}
                        alt="Uploaded photo preview"
                        className="h-6 w-6 rounded object-cover"
                      />
                      <span className="max-w-[140px] truncate">{draft.photoName ?? "Your photo"}</span>
                      <button
                        type="button"
                        onClick={() => setPhoto(null, null)}
                        aria-label="Remove uploaded photo"
                        className="rounded-full p-0.5 text-[#5c5852] hover:bg-black/10 hover:text-[#171717]"
                      >
                        <X className="h-3.5 w-3.5" aria-hidden="true" />
                      </button>
                    </span>
                  ) : null}

                  {draft.referencePreviewUrl ? (
                    <span className="inline-flex items-center gap-2 rounded-lg border border-[#e6e2d8] bg-[#fafaf7] py-1 pr-2 pl-1 text-xs font-medium text-[#171717]">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        src={draft.referencePreviewUrl}
                        alt="Uploaded reference preview"
                        className="h-6 w-6 rounded object-cover"
                      />
                      <span className="max-w-[140px] truncate">
                        Ref: {draft.referenceName ?? "Reference"}
                      </span>
                      <button
                        type="button"
                        onClick={() => setReference(null, null)}
                        aria-label="Remove reference design"
                        className="rounded-full p-0.5 text-[#5c5852] hover:bg-black/10 hover:text-[#171717]"
                      >
                        <X className="h-3.5 w-3.5" aria-hidden="true" />
                      </button>
                    </span>
                  ) : null}
                </div>
              ) : null}

              {/* Prompt Input */}
              <div className="relative">
                <label htmlFor="hero-creative-prompt" className="sr-only">
                  Describe what you want to create
                </label>
                <textarea
                  id="hero-creative-prompt"
                  rows={2}
                  value={draft.prompt}
                  onChange={(e) => {
                    setPrompt(e.target.value);
                    if (composerHint) setComposerHint(null);
                  }}
                  placeholder={ROTATING_PLACEHOLDERS[placeholderIdx]}
                  className="font-ui w-full resize-none bg-transparent text-base leading-relaxed text-[#171717] placeholder:text-[#8b867d] focus:outline-none sm:text-lg"
                />
              </div>

              {/* Contextual Controls Bar */}
              <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-[#f2efe9] pt-4">
                <div className="flex flex-wrap items-center gap-2">
                  {/* Photo Upload */}
                  <input
                    ref={photoInputRef}
                    type="file"
                    accept="image/png,image/jpeg,image/webp"
                    className="hidden"
                    onChange={(e) => handleImageSelected(e.target.files?.[0], "photo")}
                  />
                  <button
                    type="button"
                    onClick={() => photoInputRef.current?.click()}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3 py-2 text-xs font-semibold text-[#171717] transition-colors hover:border-[#171717] sm:text-sm"
                  >
                    <ImagePlus className="h-4 w-4 text-[#FF765F]" aria-hidden="true" />
                    <span>Add photo</span>
                  </button>

                  {/* Reference Design Upload */}
                  <input
                    ref={referenceInputRef}
                    type="file"
                    accept="image/png,image/jpeg,image/webp"
                    className="hidden"
                    onChange={(e) => handleImageSelected(e.target.files?.[0], "reference")}
                  />
                  <button
                    type="button"
                    onClick={() => referenceInputRef.current?.click()}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3 py-2 text-xs font-semibold text-[#171717] transition-colors hover:border-[#171717] sm:text-sm"
                  >
                    <Layers className="h-4 w-4 text-[#3455DB]" aria-hidden="true" />
                    <span>Reference</span>
                  </button>

                  {/* Format Popover Selector */}
                  <div className="relative" ref={formatMenuRef}>
                    <button
                      type="button"
                      onClick={() => setFormatMenuOpen((prev) => !prev)}
                      aria-expanded={formatMenuOpen}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3 py-2 text-xs font-semibold text-[#171717] transition-colors hover:border-[#171717] sm:text-sm"
                    >
                      <span>{activeFormat ? activeFormat.label : "Auto format"}</span>
                      <span className="text-[11px] font-normal text-[#5c5852]">
                        {activeFormat ? activeFormat.aspect_ratio : "from prompt"}
                      </span>
                      <ChevronDown className="h-3.5 w-3.5 text-[#5c5852]" aria-hidden="true" />
                    </button>

                    {formatMenuOpen ? (
                      <div className="absolute left-0 z-30 mt-2 w-64 rounded-xl border border-[#e6e2d8] bg-white p-1.5 shadow-lg">
                        <button
                          type="button"
                          onClick={() => {
                            setFormatKey("auto");
                            setFormatMenuOpen(false);
                          }}
                          className={`mb-1 flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-xs transition-colors ${
                            draft.formatKey === "auto"
                              ? "bg-[#171717] text-[#fafaf7]"
                              : "text-[#171717] hover:bg-[#f2efe9]"
                          }`}
                        >
                          <span className="font-medium">Auto format</span>
                          <span className={draft.formatKey === "auto" ? "text-[#F6DF85]" : "text-[#5c5852]"}>
                            From prompt
                          </span>
                        </button>
                        {formats.map((fmt) => {
                          const selected = fmt.key === draft.formatKey;
                          return (
                            <button
                              key={fmt.key}
                              type="button"
                              onClick={() => {
                                setFormatKey(fmt.key);
                                setFormatMenuOpen(false);
                              }}
                              className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-xs transition-colors ${
                                selected
                                  ? "bg-[#171717] text-[#fafaf7]"
                                  : "text-[#171717] hover:bg-[#f2efe9]"
                              }`}
                            >
                              <span className="font-medium">{fmt.label}</span>
                              <span
                                className={
                                  selected ? "text-[#F6DF85]" : "text-[#5c5852]"
                                }
                              >
                                {fmt.width}×{fmt.height}
                              </span>
                            </button>
                          );
                        })}
                      </div>
                    ) : null}
                  </div>
                </div>

                {/* Right Actions: Surprise Me + Create */}
                <div className="flex w-full items-center justify-end gap-2 sm:w-auto">
                  <button
                    type="button"
                    onClick={handleSurpriseMe}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#F6DF85]/60 px-3.5 py-2.5 text-xs font-semibold text-[#171717] transition-colors hover:bg-[#F6DF85] sm:text-sm"
                  >
                    <Shuffle className="h-3.5 w-3.5" aria-hidden="true" />
                    <span>Surprise Me</span>
                  </button>

                  <button
                    type="submit"
                    disabled={isAnalyzing || isUploadingAsset}
                    className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-[#171717] px-5 py-2.5 text-sm font-semibold text-[#fafaf7] transition-colors hover:bg-[#3455DB] disabled:opacity-60 sm:flex-initial"
                  >
                    <span>
                      {isUploadingAsset
                        ? "Processing image..."
                        : isAnalyzing
                        ? "Composing..."
                        : "Create"}
                    </span>
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </button>
                </div>
              </div>

              {composerHint ? (
                <p role="status" className="mt-3 text-xs font-medium text-[#FF765F]">
                  {composerHint}
                </p>
              ) : null}
            </form>

            {/* Recent Prompts (Only shown when locally present) */}
            {recentPrompts.length > 0 ? (
              <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-[#f2efe9] pt-3">
                <span className="text-xs font-medium text-[#5c5852]">Recent:</span>
                {recentPrompts.map((item) => (
                  <button
                    key={item}
                    type="button"
                    onClick={() => setPrompt(item)}
                    className="max-w-[230px] truncate rounded-lg bg-[#f2efe9] px-2.5 py-1 text-xs text-[#171717] transition-colors hover:bg-[#DDD6FE]"
                    title={item}
                  >
                    {item}
                  </button>
                ))}
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </section>
  );
}
