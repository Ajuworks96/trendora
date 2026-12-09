import { StudioShell } from "@/components/StudioShell";
import { getCapabilities, getFormats } from "@/lib/api";
import type { OutputFormatSpec } from "@/types/system";

const FALLBACK_FORMATS: OutputFormatSpec[] = [
  {
    key: "instagram_story",
    label: "Instagram Story",
    width: 1080,
    height: 1920,
    aspect_ratio: "9:16",
    safe_area: { top: 250, right: 72, bottom: 320, left: 72, grid_crop_box: null },
    notes: "Clears Instagram Story profile header and bottom reply/send bar.",
  },
];

export default async function HomePage() {
  const [formatsRes, capabilities] = await Promise.all([getFormats(), getCapabilities()]);
  const formats = formatsRes?.formats?.length ? formatsRes.formats : FALLBACK_FORMATS;

  return <StudioShell formats={formats} capabilities={capabilities} />;
}
