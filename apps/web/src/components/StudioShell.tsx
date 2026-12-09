"use client";

import { useState } from "react";
import { ArrowRight, ImagePlus, Layers, Lock, SlidersHorizontal, Type } from "lucide-react";
import type { CapabilitiesResponse, OutputFormatSpec } from "@/types/system";

interface StudioShellProps {
  formats: OutputFormatSpec[];
  capabilities: CapabilitiesResponse | null;
}

const SAMPLE_PROMPTS = [
  {
    label: "Malayalam Story",
    text: "Create a premium Instagram story about hope in Malayalam.",
  },
  {
    label: "Photo Birthday",
    text: "Create a premium birthday poster without changing my face.",
  },
  {
    label: "Luxury Ad",
    text: "Create a luxury perfume advertisement.",
  },
  {
    label: "Manglish Minimal",
    text: "Minimal WhatsApp status about friendship in Manglish.",
  },
];

const MALAYALAM_SPECIMENS = [
  {
    fontClass: "font-gayathri",
    family: "Gayathri",
    role: "Display Headline",
    sample: "പ്രതീക്ഷയുടെ പുതിയ പുലരി",
    meta: "Chillaksharam & rounded display terminals",
  },
  {
    fontClass: "font-noto-serif-ml",
    family: "Noto Serif Malayalam",
    role: "Editorial Quote",
    sample: "ഓരോ യാത്രയും ഒരു പുതിയ കഥയാണ് — സ്നേഹത്തോടെ.",
    meta: "Modulated serif contrast + clean vowel signs",
  },
  {
    fontClass: "font-manjari",
    family: "Manjari",
    role: "Warm Body & Wishes",
    sample: "ജന്മദിനാശംസകൾ • സന്തോഷവും സമാധാനവും നിറയട്ടെ",
    meta: "Conjunct shaping with generous 1.55 line height",
  },
  {
    fontClass: "font-noto-sans-ml",
    family: "Noto Sans Malayalam",
    role: "Bilingual Mixed Copy",
    sample: "കേരളത്തിന്റെ സ്വന്തം Handcrafted Coffee — ₹299",
    meta: "Mixed Malayalam + Latin + price lock alignment",
  },
];

export function StudioShell({ formats, capabilities }: StudioShellProps) {
  const [prompt, setPrompt] = useState("");
  const [selectedFormat, setSelectedFormat] = useState<string>(formats[0]?.key ?? "instagram_story");
  const [textLock, setTextLock] = useState(true);
  const [foundationNotice, setFoundationNotice] = useState<string | null>(null);

  const activeFormat = formats.find((fmt) => fmt.key === selectedFormat) ?? formats[0];

  function handleComposerSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = prompt.trim();
    if (!trimmed) {
      setFoundationNotice("Enter an idea in English, Malayalam, or Manglish to preview your brief.");
      return;
    }
    setFoundationNotice(
      `Milestone 01 Application Shell active (${
        capabilities?.llm_active_mode ?? "rules"
      } mode, ${activeFormat?.width ?? 1080}×${
        activeFormat?.height ?? 1920
      }). Creative Intelligence & 3-Variation Rendering activate in Milestones 02–04.`
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-16">
      {/* Editorial Hero */}
      <section className="max-w-3xl">
        <p className="font-grotesk text-xs font-medium tracking-[0.16em] text-[#a64329] uppercase">
          Milestone 01 — Project Foundation
        </p>
        <h1 className="font-editorial mt-3 text-4xl font-semibold tracking-tight text-[#141311] sm:text-6xl">
          Think it. Create it. Post it.
        </h1>
        <p className="mt-5 max-w-2xl text-base leading-relaxed text-[#5a564e] sm:text-lg">
          Turn your thoughts, photos and ideas into beautiful social media creatives. No design
          skills required.
        </p>
      </section>

      {/* Primary Single-Prompt Studio Composer */}
      <section className="mt-10 border border-[#dbd5c9] bg-white p-5 sm:p-8">
        <form onSubmit={handleComposerSubmit} className="space-y-6">
          <div>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <label
                htmlFor="creative-prompt"
                className="font-grotesk text-xs font-semibold tracking-[0.12em] text-[#141311] uppercase"
              >
                Describe your creative idea (English, മലയാളം, or Manglish)
              </label>
              <button
                type="button"
                onClick={() => setTextLock((prev) => !prev)}
                className={`inline-flex items-center gap-1.5 border px-2.5 py-1 text-xs font-medium transition-colors ${
                  textLock
                    ? "border-[#141311] bg-[#141311] text-[#f6f3ec]"
                    : "border-[#dbd5c9] bg-[#f6f3ec] text-[#5a564e]"
                }`}
              >
                <Lock className="h-3 w-3" aria-hidden="true" />
                <span>Text-Lock {textLock ? "Enabled" : "Auto"}</span>
              </button>
            </div>

            <textarea
              id="creative-prompt"
              rows={3}
              value={prompt}
              onChange={(e) => {
                setPrompt(e.target.value);
                if (foundationNotice) setFoundationNotice(null);
              }}
              placeholder="e.g. Create a premium Instagram story about hope in Malayalam — പ്രതീക്ഷയുടെ പുതിയ പുലരി"
              className="mt-3 w-full resize-none border border-[#dbd5c9] bg-[#fcfbf8] p-4 text-base text-[#141311] placeholder:text-[#8b857a] focus:border-[#141311] focus:outline-none"
            />

            <div className="mt-3 flex flex-wrap gap-2">
              {SAMPLE_PROMPTS.map((item) => (
                <button
                  key={item.label}
                  type="button"
                  onClick={() => {
                    setPrompt(item.text);
                    setFoundationNotice(null);
                  }}
                  className="border border-[#dbd5c9] bg-[#f6f3ec] px-3 py-1.5 text-xs font-medium text-[#141311] transition-colors hover:border-[#141311]"
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>

          {/* Controls Row: Format + Planned Uploads */}
          <div className="grid gap-4 border-t border-[#ede8dd] pt-5 md:grid-cols-12">
            <div className="md:col-span-5">
              <label
                htmlFor="format-select"
                className="flex items-center gap-1.5 text-xs font-semibold tracking-[0.08em] text-[#5a564e] uppercase"
              >
                <SlidersHorizontal className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Creative Format</span>
              </label>
              <select
                id="format-select"
                value={selectedFormat}
                onChange={(e) => setSelectedFormat(e.target.value)}
                className="mt-2 w-full border border-[#dbd5c9] bg-[#fcfbf8] px-3 py-2.5 text-sm text-[#141311] focus:border-[#141311] focus:outline-none"
              >
                {formats.map((fmt) => (
                  <option key={fmt.key} value={fmt.key}>
                    {fmt.label} ({fmt.width} × {fmt.height})
                  </option>
                ))}
              </select>
              {activeFormat ? (
                <p className="mt-1.5 text-xs text-[#5a564e]">{activeFormat.notes}</p>
              ) : null}
            </div>

            <div className="md:col-span-4">
              <span className="flex items-center gap-1.5 text-xs font-semibold tracking-[0.08em] text-[#5a564e] uppercase">
                <ImagePlus className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Photo &amp; Reference Uploads</span>
              </span>
              <div className="mt-2 grid grid-cols-2 gap-2">
                <div className="border border-dashed border-[#dbd5c9] bg-[#fcfbf8] px-3 py-2.5 text-xs text-[#5a564e]">
                  Your Photo <span className="block text-[11px] text-[#8b857a]">Activates M3/M5</span>
                </div>
                <div className="border border-dashed border-[#dbd5c9] bg-[#fcfbf8] px-3 py-2.5 text-xs text-[#5a564e]">
                  Reference <span className="block text-[11px] text-[#8b857a]">Activates M3/M5</span>
                </div>
              </div>
            </div>

            <div className="flex items-end md:col-span-3">
              <button
                type="submit"
                className="inline-flex w-full items-center justify-center gap-2 bg-[#a64329] px-5 py-3 text-sm font-medium text-white transition-colors hover:bg-[#8d3620]"
              >
                <span>Generate</span>
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>
          </div>

          {foundationNotice ? (
            <div
              role="status"
              className="border-l-2 border-[#a64329] bg-[#f6f3ec] px-4 py-3 text-sm text-[#141311]"
            >
              {foundationNotice}
            </div>
          ) : null}
        </form>
      </section>

      {/* Honest Product Philosophy */}
      <section className="mt-14 grid gap-6 border-t border-[#dbd5c9] pt-10 md:grid-cols-3">
        <div>
          <p className="font-grotesk text-xs font-semibold tracking-[0.12em] text-[#5a564e] uppercase">
            01 — Intent &amp; Text-Lock
          </p>
          <h2 className="font-editorial mt-2 text-xl font-medium text-[#141311]">
            Understands your language
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-[#5a564e]">
            Parses English, Malayalam, and Manglish ideas into structured briefs while locking exact
            names, quotes, phone numbers, and prices against accidental rewrites.
          </p>
        </div>

        <div>
          <p className="font-grotesk text-xs font-semibold tracking-[0.12em] text-[#5a564e] uppercase">
            02 — Proprietary Layout
          </p>
          <h2 className="font-editorial mt-2 text-xl font-medium text-[#141311]">
            Three distinct compositions
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-[#5a564e]">
            Generates three structured variations differing in visual hierarchy, typography pairing,
            and face-safe photo framing—never a repetitive background color swap.
          </p>
        </div>

        <div>
          <p className="font-grotesk text-xs font-semibold tracking-[0.12em] text-[#5a564e] uppercase">
            03 — Verified Delivery
          </p>
          <h2 className="font-editorial mt-2 text-xl font-medium text-[#141311]">
            Shaped &amp; inspected pixels
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-[#5a564e]">
            Renders real Unicode fonts via HarfBuzz/Chromium, validates zero clipping and safe
            margins, and exports crisp platform-ready PNG and JPEG creatives.
          </p>
        </div>
      </section>

      {/* Live Malayalam Typography Showcase (Verified Local SIL OFL 1.1 Fonts) */}
      <section className="mt-14 border-t border-[#dbd5c9] pt-10">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="inline-flex items-center gap-1.5 font-grotesk text-xs font-semibold tracking-[0.12em] text-[#a64329] uppercase">
              <Type className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Verified Offline Font Stack (SIL OFL 1.1)</span>
            </p>
            <h2 className="font-editorial mt-2 text-2xl font-semibold text-[#141311] sm:text-3xl">
              Malayalam Typography Showcase
            </h2>
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs text-[#5a564e]">
            <Layers className="h-3.5 w-3.5" aria-hidden="true" />
            <span>{capabilities?.bundled_fonts_count ?? 9} licensed font families bundled locally</span>
          </span>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          {MALAYALAM_SPECIMENS.map((item) => (
            <div key={item.family} className="border border-[#dbd5c9] bg-white p-6">
              <div className="flex items-center justify-between text-xs text-[#5a564e]">
                <span className="font-semibold text-[#141311]">{item.family}</span>
                <span>{item.role}</span>
              </div>
              <p className={`${item.fontClass} mt-4 text-2xl text-[#141311]`}>{item.sample}</p>
              <p className="mt-3 text-xs text-[#5a564e]">{item.meta}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
