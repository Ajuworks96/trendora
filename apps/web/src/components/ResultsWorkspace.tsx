"use client";

import { useRef, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowUpRight,
  Code2,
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
  Trash2,
  Type,
} from "lucide-react";
import { CreativeDocumentStage } from "@/components/CreativeDocumentStage";
import { useCreations } from "@/components/CreationsContext";
import { CURATED_CREATIVES } from "@/data/curatedCreatives";
import {
  composeCreatives,
  deleteCreativeAsset,
  exportCreativeDocument,
  resolveAssetUrl,
  uploadCreativeAsset,
} from "@/lib/api";
import type {
  CreativeDocument,
  CreativeSpecification,
  ExportResponse,
  OutputFormatSpec,
} from "@/types/system";

interface ResultsWorkspaceProps {
  formats: OutputFormatSpec[];
  showWorkspaceFirst: boolean;
}

const STRATEGY_LABELS: Record<CreativeSpecification["variation_strategy"], string> = {
  editorial_clarity: "Editorial Clarity",
  visual_storyteller: "Visual Storyteller",
  bold_poster: "Bold Poster",
};

const FAMILY_LABELS: Record<string, string> = {
  swiss_editorial_grid: "Editorial Grid",
  full_bleed_atmospheric: "Atmospheric Bleed",
  asymmetric_split_panel: "Split Panel",
  arched_portrait_frame: "Arched Frame",
  polaroid_scrapbook: "Scrapbook Print",
  letterbox_cinema: "Cinema Frame",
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
    composeResult,
    setComposeResult,
  } = useCreations();

  const [activeVariationSlot, setActiveVariationSlot] = useState<1 | 2 | 3>(1);
  const [editingText, setEditingText] = useState(false);
  const [resizeOpen, setResizeOpen] = useState(false);
  const [styleOpen, setStyleOpen] = useState(false);
  const [inspectDocOpen, setInspectDocOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [fullscreenDraftOpen, setFullscreenDraftOpen] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [lastExport, setLastExport] = useState<ExportResponse | null>(null);

  const replacePhotoRef = useRef<HTMLInputElement>(null);

  const resolvedFormatKey =
    composeResult?.brief.output_format ?? intelligenceResult?.brief.output_format ?? draft.formatKey;
  const activeFormat = formats.find((fmt) => fmt.key === resolvedFormatKey) ?? formats[0];
  const savedItems = CURATED_CREATIVES.filter((item) => savedIds.includes(item.id));
  const selectedStyleItem = CURATED_CREATIVES.find((item) => item.id === draft.styleId) ?? null;

  const activeSpec: CreativeSpecification | null =
    composeResult?.variations.find((v) => v.variation_index === activeVariationSlot) ??
    intelligenceResult?.variations.find((v) => v.variation_index === activeVariationSlot) ??
    composeResult?.variations[0] ??
    intelligenceResult?.variations[0] ??
    null;

  const activeDocument: CreativeDocument | null =
    composeResult?.documents.find((d) => d.variation_index === activeVariationSlot) ??
    composeResult?.documents[0] ??
    null;

  const hasActiveDraft =
    Boolean(composeResult) ||
    Boolean(intelligenceResult) ||
    Boolean(draft.prompt.trim()) ||
    Boolean(draft.photoPreviewUrl) ||
    Boolean(draft.photoAssetId) ||
    Boolean(draft.referencePreviewUrl) ||
    showWorkspaceFirst;

  async function refreshComposition(overrides?: {
    prompt?: string;
    formatKey?: string;
    styleId?: string | null;
    photoAssetId?: string | null;
    hasPhoto?: boolean;
  }) {
    const promptText =
      (overrides?.prompt ?? draft.prompt).trim() ||
      "Create a polished social media creative using my uploaded photo";
    setIsRefreshing(true);
    setStatusMessage(null);
    const resolvedPhotoId =
      overrides?.photoAssetId !== undefined ? overrides.photoAssetId : draft.photoAssetId;
    const { data, error } = await composeCreatives({
      prompt: promptText,
      format_key: overrides?.formatKey ?? (draft.formatKey || "auto"),
      style_id: overrides?.styleId !== undefined ? overrides.styleId : draft.styleId,
      photo_asset_id: resolvedPhotoId,
      reference_asset_id: draft.referenceAssetId,
      has_user_photo: overrides?.hasPhoto ?? Boolean(draft.photoPreviewUrl || resolvedPhotoId),
      has_reference_design: Boolean(draft.referencePreviewUrl || draft.referenceAssetId),
      preserve_face: true,
    });
    setIsRefreshing(false);
    if (error) {
      setStatusMessage(error);
      return;
    }
    if (data) {
      setComposeResult(data);
      setLastExport(null);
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
      if (typeof reader.result !== "string") return;
      const localUrl = reader.result;
      setIsRefreshing(true);
      const { data: uploaded, error: uploadErr, unreachable } = await uploadCreativeAsset(
        file,
        "user_photo"
      );
      if (uploadErr && !unreachable) {
        setIsRefreshing(false);
        setStatusMessage(uploadErr);
        return;
      }

      const nextAssetId = uploaded?.asset_id ?? null;
      setPhoto(localUrl, file.name, nextAssetId, uploaded?.low_resolution_warning ?? false);
      await refreshComposition({ photoAssetId: nextAssetId, hasPhoto: true });
      setStatusMessage(
        uploaded?.low_resolution_warning
          ? "Photo updated (note: low-resolution warning for large prints); face-safe layouts refreshed."
          : "Photo processed without modifying your face and all 3 creative variations updated."
      );
    };
    reader.readAsDataURL(file);
  }

  async function handleDeleteUploadedPhoto() {
    if (draft.photoAssetId) {
      await deleteCreativeAsset(draft.photoAssetId);
    }
    setPhoto(null, null, null, false);
    await refreshComposition({ photoAssetId: null, hasPhoto: false });
    setStatusMessage("Uploaded photograph deleted from workspace and storage.");
  }

  async function handleExportFormat(format: "png" | "jpeg" | "svg", triggerDownload = true) {
    if (!activeDocument) {
      setStatusMessage("Create or compose a design first before exporting.");
      return;
    }
    setIsExporting(true);
    setStatusMessage(`Rendering ${activeDocument.canvas.width}×${activeDocument.canvas.height} ${format.toUpperCase()}...`);
    const { data, error } = await exportCreativeDocument({
      document: activeDocument,
      format,
      locked_segments: lockedSegments,
    });
    setIsExporting(false);

    if (error || !data) {
      setStatusMessage(error || "Export failed.");
      return;
    }

    setLastExport(data);
    if (composeResult) {
      const nextDocs = composeResult.documents.map((doc) =>
        doc.variation_index === data.repaired_document.variation_index ? data.repaired_document : doc
      );
      setComposeResult({ ...composeResult, documents: nextDocs });
    }

    if (triggerDownload) {
      const fullUrl = resolveAssetUrl(data.download_url);
      if (fullUrl) {
        const anchor = document.createElement("a");
        anchor.href = fullUrl;
        anchor.download = `trendora-${data.document_id}.${format === "jpeg" ? "jpg" : format}`;
        document.body.appendChild(anchor);
        anchor.click();
        anchor.remove();
      }
    }

    const contrastNote = data.validation_results.checks.contrast_min_ratio
      ? ` • contrast ${data.validation_results.checks.contrast_min_ratio}:1`
      : "";
    setStatusMessage(
      `${data.width}×${data.height} ${format.toUpperCase()} ready (${Math.round(data.byte_size / 1024)} KB${contrastNote}).`
    );
  }

  async function handleShareExported() {
    if (!activeDocument) return;
    let exportRecord = lastExport;
    if (!exportRecord || exportRecord.document_id !== activeDocument.document_id) {
      setIsExporting(true);
      const { data, error } = await exportCreativeDocument({
        document: activeDocument,
        format: "png",
        locked_segments: lockedSegments,
      });
      setIsExporting(false);
      if (error || !data) {
        setStatusMessage(error || "Unable to prepare share image.");
        return;
      }
      exportRecord = data;
      setLastExport(data);
    }

    const fileUrl = resolveAssetUrl(exportRecord.preview_url);
    if (!fileUrl) return;

    try {
      if (typeof navigator !== "undefined" && typeof navigator.share === "function") {
        const blob = await fetch(fileUrl).then((r) => r.blob());
        const file = new File(
          [blob],
          `trendora-${exportRecord.document_id}.${exportRecord.format === "jpeg" ? "jpg" : exportRecord.format}`,
          { type: exportRecord.mime_type }
        );
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({
            title: "TRENDORA Creative",
            text: activeSpec?.copy.headline ?? "Created with TRENDORA AI",
            files: [file],
          });
          return;
        }
        await navigator.share({
          title: "TRENDORA Creative",
          text: activeSpec?.copy.headline ?? "Created with TRENDORA AI",
          url: window.location.href,
        });
        return;
      }
    } catch {
      // User dismissed share or share unavailable
    }

    const downloadUrl = resolveAssetUrl(exportRecord.download_url);
    if (downloadUrl) {
      window.open(downloadUrl, "_blank", "noopener,noreferrer");
    }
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

  const lockedSegments =
    composeResult?.brief.text_lock.locked_segments ??
    intelligenceResult?.brief.text_lock.locked_segments ??
    [];
  const isTextLocked =
    composeResult?.brief.text_lock.enabled ??
    intelligenceResult?.brief.text_lock.enabled ??
    false;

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
                const docForSlot = composeResult?.documents.find((d) => d.variation_index === slot);
                const specForSlot =
                  composeResult?.variations.find((v) => v.variation_index === slot) ??
                  intelligenceResult?.variations.find((v) => v.variation_index === slot);
                const label = specForSlot
                  ? `0${slot} • ${STRATEGY_LABELS[specForSlot.variation_strategy]}`
                  : `Variation 0${slot}`;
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
                    <span>{label}</span>
                    {docForSlot ? (
                      <span className={`ml-1.5 hidden text-[11px] sm:inline ${active ? "text-[#F6DF85]" : "text-[#8b867d]"}`}>
                        ({FAMILY_LABELS[docForSlot.style_config.composition_family] ?? docForSlot.style_config.composition_family})
                      </span>
                    ) : null}
                  </button>
                );
              })}
            </div>

            <div className="flex flex-wrap items-center gap-2 text-xs text-[#5c5852]">
              {isTextLocked ? (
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

          {/* Focal Stage: Proportional CreativeDocument v1.0.0 Canvas */}
          <div className="mt-8 flex flex-col items-center">
            {activeDocument ? (
              <div className="relative flex w-full flex-col items-center">
                <div className="mb-3 flex w-full max-w-[540px] items-center justify-between text-xs text-[#5c5852]">
                  <span>
                    {FAMILY_LABELS[activeDocument.style_config.composition_family] ??
                      activeDocument.style_config.composition_family}{" "}
                    · {activeDocument.style_config.font_pairing.display} +{" "}
                    {activeDocument.style_config.font_pairing.body}
                  </span>
                  <button
                    type="button"
                    onClick={() => setFullscreenDraftOpen(true)}
                    aria-label="Open full-screen preview"
                    className="inline-flex items-center gap-1 rounded-lg border border-[#e6e2d8] bg-[#fafaf7] px-2.5 py-1 font-semibold text-[#171717] hover:border-[#171717]"
                  >
                    <Expand className="h-3.5 w-3.5" aria-hidden="true" />
                    <span>Expand</span>
                  </button>
                </div>

                <CreativeDocumentStage
                  document={activeDocument}
                  fallbackPhotoUrl={draft.photoPreviewUrl}
                  maxWidthPx={activeDocument.canvas.width > activeDocument.canvas.height ? 720 : 420}
                  maxHeightPx={560}
                />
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
                    Tap Regenerate below or compose from the Create screen to render all 3 layouts.
                  </p>
                </div>
              </div>
            )}

            {/* Make It Mine Reference Palette Strip (when active) */}
            {composeResult?.reference_analysis ? (
              <div className="mt-5 flex w-full max-w-xl flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] px-4 py-3 text-xs">
                <div>
                  <span className="font-semibold text-[#171717]">Make It Mine palette:</span>{" "}
                  <span className="text-[#5c5852]">
                    {composeResult.reference_analysis.brightness_polarity} ·{" "}
                    {composeResult.reference_analysis.dominant_visual_zone} focus (Pillow CV)
                  </span>
                </div>
                <div className="flex items-center gap-1.5">
                  {composeResult.reference_analysis.extracted_palette_hex.map((hex) => (
                    <span
                      key={hex}
                      title={hex}
                      className="h-5 w-5 rounded-full border border-black/15"
                      style={{ backgroundColor: hex }}
                    />
                  ))}
                </div>
              </div>
            ) : null}

            {/* Art Direction Rationale Note */}
            {activeSpec ? (
              <div className="mt-4 max-w-xl text-center">
                <p className="font-ui text-xs leading-relaxed text-[#5c5852]">
                  <strong className="text-[#171717]">Creative direction:</strong>{" "}
                  {activeDocument?.design_rationale || activeSpec.design_rationale}
                </p>
                <p className="mt-1 font-ui text-[11px] text-[#8b867d]">
                  Playwright Chromium + HarfBuzz Malayalam shaping · PNG &amp; JPEG export ready
                  {activeDocument?.export_capabilities.svg ? " · SVG compatible" : ""}.
                </p>
              </div>
            ) : null}

            {/* Minimal Studio Action Toolbar */}
            <div className="mt-6 flex w-full max-w-3xl flex-wrap items-center justify-center gap-2.5">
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
                <span>{draft.photoPreviewUrl || draft.photoAssetId ? "Replace photo" : "Add photo"}</span>
              </button>

              {draft.photoPreviewUrl || draft.photoAssetId ? (
                <button
                  type="button"
                  onClick={handleDeleteUploadedPhoto}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#FF765F]"
                >
                  <Trash2 className="h-4 w-4 text-[#FF765F]" aria-hidden="true" />
                  <span>Delete photo</span>
                </button>
              ) : null}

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
                onClick={() => refreshComposition()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3.5 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717] disabled:opacity-60"
              >
                <RefreshCw className={`h-4 w-4 ${isRefreshing ? "animate-spin" : ""}`} aria-hidden="true" />
                <span>{isRefreshing ? "Updating..." : "Regenerate"}</span>
              </button>

              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  disabled={isExporting || !activeDocument}
                  onClick={() => handleExportFormat("png", true)}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-[#171717] px-4 py-2.5 text-xs font-semibold text-[#fafaf7] transition-colors hover:bg-[#3455DB] disabled:opacity-60"
                >
                  <Download className="h-4 w-4" aria-hidden="true" />
                  <span>{isExporting ? "Rendering..." : "Download PNG"}</span>
                </button>

                <button
                  type="button"
                  disabled={isExporting || !activeDocument}
                  onClick={() => handleExportFormat("jpeg", true)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717] disabled:opacity-60"
                >
                  <span>JPEG</span>
                </button>

                {activeDocument?.export_capabilities.svg ? (
                  <button
                    type="button"
                    disabled={isExporting}
                    onClick={() => handleExportFormat("svg", true)}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717] disabled:opacity-60"
                  >
                    <span>SVG</span>
                  </button>
                ) : null}

                <button
                  type="button"
                  disabled={isExporting || !activeDocument}
                  onClick={handleShareExported}
                  aria-label="Share exported creative"
                  className="inline-flex items-center gap-1.5 rounded-xl border border-[#e6e2d8] bg-[#fafaf7] px-3 py-2.5 text-xs font-semibold text-[#171717] hover:border-[#171717] disabled:opacity-60"
                >
                  <Share2 className="h-4 w-4 text-[#FF765F]" aria-hidden="true" />
                  <span>Share</span>
                </button>
              </div>
            </div>

            {lastExport && activeDocument && lastExport.document_id === activeDocument.document_id ? (
              <div className="mt-4 flex flex-wrap items-center justify-center gap-2 text-[11px] font-medium text-[#171717]">
                <span className="rounded-lg bg-[#B8DDAD]/60 px-2.5 py-1">
                  {lastExport.width}×{lastExport.height} exact
                </span>
                <span className="rounded-lg bg-[#DDD6FE]/70 px-2.5 py-1">
                  Fonts {lastExport.validation_results.checks.fonts_loaded ? "loaded" : "checked"}
                </span>
                <span className="rounded-lg bg-[#F6DF85]/70 px-2.5 py-1">
                  Text overflow: {lastExport.validation_results.checks.no_text_overflow ? "none" : "adjusted"}
                </span>
                {lastExport.validation_results.checks.contrast_min_ratio ? (
                  <span className="rounded-lg bg-[#f2efe9] px-2.5 py-1">
                    Contrast {lastExport.validation_results.checks.contrast_min_ratio}:1
                  </span>
                ) : null}
                <a
                  href={resolveAssetUrl(lastExport.download_url) ?? "#"}
                  download={`trendora-${lastExport.document_id}.${lastExport.format === "jpeg" ? "jpg" : lastExport.format}`}
                  className="inline-flex items-center gap-1 rounded-lg border border-[#171717] px-2.5 py-1 font-semibold hover:bg-[#171717] hover:text-[#fafaf7]"
                >
                  <span>Save {lastExport.format.toUpperCase()}</span>
                </a>
              </div>
            ) : null}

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
                      await refreshComposition({ prompt: draft.prompt });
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
                      await refreshComposition({ formatKey: fmt.key });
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
                      await refreshComposition({ styleId: item.id });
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

            {/* Optional Creative Document v1.0.0 Inspector */}
            {activeDocument ? (
              <div className="mt-5 w-full max-w-2xl text-center">
                <button
                  type="button"
                  onClick={() => setInspectDocOpen((prev) => !prev)}
                  className="inline-flex items-center gap-1.5 font-ui text-xs font-medium text-[#5c5852] hover:text-[#171717]"
                >
                  <Code2 className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>{inspectDocOpen ? "Hide document blueprint" : "View document schema & layout checks"}</span>
                </button>

                {inspectDocOpen ? (
                  <div className="mt-3 rounded-2xl border border-[#e6e2d8] bg-[#fafaf7] p-4 text-left text-xs text-[#171717]">
                    <div className="flex flex-wrap gap-2">
                      <span className="rounded-md bg-white px-2 py-1 border border-[#e6e2d8]">
                        Schema v{activeDocument.schema_version}
                      </span>
                      <span className="rounded-md bg-white px-2 py-1 border border-[#e6e2d8]">
                        Safe area: {activeDocument.validation_results.checks.safe_area_compliant ? "OK" : "Warn"}
                      </span>
                      <span className="rounded-md bg-white px-2 py-1 border border-[#e6e2d8]">
                        Zero overlaps: {activeDocument.validation_results.checks.no_text_group_overlaps ? "OK" : "Warn"}
                      </span>
                      <span className="rounded-md bg-white px-2 py-1 border border-[#e6e2d8]">
                        Face safe: {activeDocument.validation_results.checks.face_avoidance_verified ? "OK" : "Warn"}
                      </span>
                      <span className="rounded-md bg-white px-2 py-1 border border-[#e6e2d8]">
                        Fonts verified: {activeDocument.validation_results.checks.fonts_verified ? "OK" : "Fallback"}
                      </span>
                      {lockedSegments.length > 0 ? (
                        <span className="rounded-md bg-[#DDD6FE] px-2 py-1">
                          Locked: {lockedSegments.join(", ")}
                        </span>
                      ) : null}
                    </div>
                    <pre className="mt-3 max-h-60 overflow-auto rounded-xl bg-[#171717] p-3 text-[11px] leading-relaxed text-[#fafaf7]">
                      {JSON.stringify(activeDocument, null, 2)}
                    </pre>
                  </div>
                ) : null}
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
      {fullscreenDraftOpen && activeDocument ? (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Full-screen studio stage"
          onClick={() => setFullscreenDraftOpen(false)}
          className="fixed inset-0 z-50 flex items-center justify-center bg-[#171717]/90 p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="flex w-full max-w-3xl flex-col items-center gap-3 rounded-2xl bg-[#fafaf7] p-4 sm:p-6"
          >
            <div className="flex w-full items-center justify-between">
              <span className="font-display text-sm font-bold text-[#171717]">
                {activeFormat?.label} ({activeFormat?.width}×{activeFormat?.height})
              </span>
              <button
                type="button"
                onClick={() => setFullscreenDraftOpen(false)}
                className="rounded-lg bg-[#171717] px-3 py-1.5 text-xs font-semibold text-[#fafaf7]"
              >
                Close
              </button>
            </div>
            <CreativeDocumentStage
              document={activeDocument}
              fallbackPhotoUrl={draft.photoPreviewUrl}
              maxWidthPx={760}
              maxHeightPx={680}
            />
          </div>
        </div>
      ) : null}
    </div>
  );
}
