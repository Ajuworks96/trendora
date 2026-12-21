"use client";

import { useEffect, useRef, useState } from "react";
import { resolveAssetUrl } from "@/lib/api";
import type { CreativeDocument, CreativeLayer } from "@/types/system";

interface CreativeDocumentStageProps {
  document: CreativeDocument;
  fallbackPhotoUrl?: string | null;
  maxWidthPx?: number;
  maxHeightPx?: number;
  className?: string;
}

function resolveMaskRadius(shape: string, width: number, radiusPx: number): string {
  if (shape === "arch_top" || shape === "arch") {
    const r = Math.max(radiusPx, Math.round(width * 0.5));
    return `${r}px ${r}px 12px 12px`;
  }
  if (shape === "oval") {
    return "9999px";
  }
  return `${radiusPx}px`;
}

function renderLayer(layer: CreativeLayer, fallbackPhotoUrl?: string | null) {
  const baseStyle: React.CSSProperties = {
    position: "absolute",
    left: `${layer.position.x}px`,
    top: `${layer.position.y}px`,
    width: `${layer.dimensions.width}px`,
    height: `${layer.dimensions.height}px`,
    opacity: layer.opacity,
    transform: layer.transform.rotation_deg
      ? `rotate(${layer.transform.rotation_deg}deg)`
      : undefined,
    transformOrigin: "center center",
    zIndex: layer.z_index,
  };

  if (layer.type === "shape") {
    const radius =
      layer.shape === "circle" || layer.shape === "pill"
        ? "9999px"
        : resolveMaskRadius(layer.shape, layer.dimensions.width, layer.border_radius_px);
    return (
      <div
        key={layer.layer_id}
        style={{
          ...baseStyle,
          backgroundColor: layer.fill,
          borderRadius: radius,
          border: layer.stroke
            ? `${layer.stroke.width_px}px solid ${layer.stroke.color}`
            : undefined,
          boxShadow:
            layer.group_id === "grp_polaroid"
              ? "0 20px 50px rgba(23, 23, 23, 0.14)"
              : undefined,
        }}
      />
    );
  }

  if (layer.type === "frame") {
    const radius = resolveMaskRadius(layer.shape, layer.dimensions.width, layer.border_radius_px);
    return (
      <div
        key={layer.layer_id}
        style={{
          ...baseStyle,
          backgroundColor: layer.fill,
          borderRadius: radius,
          border: `${layer.stroke.width_px}px solid ${layer.stroke.color}`,
          pointerEvents: "none",
        }}
      />
    );
  }

  if (layer.type === "decorative") {
    return (
      <div
        key={layer.layer_id}
        style={{
          ...baseStyle,
          backgroundColor: layer.fill,
          borderRadius: `${layer.border_radius_px}px`,
          pointerEvents: "none",
        }}
      />
    );
  }

  if (layer.type === "image") {
    const src = resolveAssetUrl(layer.image_url) || fallbackPhotoUrl || null;
    if (!src) return null;
    const radius = resolveMaskRadius(
      layer.mask.shape,
      layer.dimensions.width,
      layer.mask.border_radius_px
    );
    return (
      <div
        key={layer.layer_id}
        style={{
          ...baseStyle,
          borderRadius: radius,
          overflow: "hidden",
        }}
      >
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={src}
          alt="Creative subject photograph"
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: `${layer.crop.focal_point.x * 100}% ${layer.crop.focal_point.y * 100}%`,
            display: "block",
          }}
        />
      </div>
    );
  }

  if (layer.type === "gradient") {
    return (
      <div
        key={layer.layer_id}
        style={{
          ...baseStyle,
          background: `linear-gradient(${layer.gradient.angle_deg}deg, ${layer.gradient.stops.join(", ")})`,
          pointerEvents: "none",
        }}
      />
    );
  }

  if (layer.type === "text") {
    const fontStack = [layer.typography.font_family, ...layer.typography.fallback_families]
      .map((f) => `"${f}"`)
      .join(", ");
    const displayContent =
      layer.wrapped_lines.length > 0 ? layer.wrapped_lines.join("\n") : layer.text;

    return (
      <div
        key={layer.layer_id}
        data-layer-role={layer.role}
        style={{
          ...baseStyle,
          display: "flex",
          flexDirection: "column",
          justifyContent: layer.role === "eyebrow" || layer.role === "footer_badge" ? "center" : "flex-start",
          fontFamily: `${fontStack}, sans-serif`,
          fontSize: `${layer.typography.font_size_px}px`,
          fontWeight: layer.typography.font_weight,
          lineHeight: layer.typography.line_height,
          letterSpacing: `${layer.typography.letter_spacing_em}em`,
          color: layer.typography.color,
          textAlign: layer.typography.text_align,
          whiteSpace: "pre-wrap",
          wordBreak: "normal",
          overflow: "visible",
        }}
      >
        {displayContent}
      </div>
    );
  }

  return null;
}

export function CreativeDocumentStage({
  document,
  fallbackPhotoUrl,
  maxWidthPx = 440,
  maxHeightPx = 560,
  className = "",
}: CreativeDocumentStageProps) {
  const hostRef = useRef<HTMLDivElement>(null);
  const aspect = document.canvas.width / Math.max(1, document.canvas.height);
  const initialW = Math.min(maxWidthPx, maxHeightPx * aspect);
  const [renderedWidth, setRenderedWidth] = useState<number>(initialW);

  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;

    const updateSize = () => {
      const parentW = el.clientWidth || maxWidthPx;
      const clampedW = Math.min(parentW, maxWidthPx, maxHeightPx * aspect);
      setRenderedWidth(Math.max(180, clampedW));
    };

    updateSize();
    const observer = new ResizeObserver(updateSize);
    observer.observe(el);
    return () => observer.disconnect();
  }, [aspect, maxHeightPx, maxWidthPx]);

  const renderedHeight = renderedWidth / aspect;
  const scale = renderedWidth / document.canvas.width;
  const sortedLayers = [...document.layers].sort((a, b) => a.z_index - b.z_index);

  const backgroundStyle =
    document.canvas.background.type === "linear_gradient" &&
    document.canvas.background.colors.length >= 2
      ? `linear-gradient(${document.canvas.background.angle_deg}deg, ${document.canvas.background.colors.join(", ")})`
      : document.canvas.background.colors[0] || "#FAFAF7";

  return (
    <div ref={hostRef} className={`flex w-full justify-center ${className}`}>
      <div
        className="relative overflow-hidden rounded-2xl border border-[#e6e2d8] shadow-md"
        style={{
          width: `${renderedWidth}px`,
          height: `${renderedHeight}px`,
        }}
      >
        <div
          style={{
            width: `${document.canvas.width}px`,
            height: `${document.canvas.height}px`,
            transform: `scale(${scale})`,
            transformOrigin: "top left",
            position: "relative",
            overflow: "hidden",
            background: backgroundStyle,
          }}
        >
          {sortedLayers.map((layer) => renderLayer(layer, fallbackPhotoUrl))}
        </div>
      </div>
    </div>
  );
}
