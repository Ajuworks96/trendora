"use client";

import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { Equal, Plus, Upload } from "lucide-react";
import { useCreations } from "@/components/CreationsContext";
import { uploadCreativeAsset } from "@/lib/api";

export function MakeItMineSection() {
  const router = useRouter();
  const fileRef = useRef<HTMLInputElement>(null);
  const { setReference, applyComposerPreset } = useCreations();
  const [uploadNotice, setUploadNotice] = useState<string | null>(null);
  const [swatches, setSwatches] = useState<string[]>([]);

  function handleReferencePicked(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setUploadNotice("Please choose a PNG, JPEG, or WebP reference image.");
      return;
    }
    const reader = new FileReader();
    reader.onload = async () => {
      if (typeof reader.result !== "string") return;
      const localUrl = reader.result;
      setReference(localUrl, file.name, null, null);
      applyComposerPreset({
        prompt: "Create an original design inspired by my uploaded reference layout.",
        formatKey: "instagram_portrait",
        styleId: "editorial",
        styleName: "Make It Mine",
      });
      setUploadNotice("Analyzing reference palette and edge balance...");

      const { data, error, unreachable } = await uploadCreativeAsset(file, "reference_design");
      if (error && !unreachable) {
        setReference(null, null, null, null);
        setSwatches([]);
        setUploadNotice(error);
        return;
      }

      if (data?.reference_analysis) {
        setReference(localUrl, file.name, data.asset_id, data.reference_analysis);
        setSwatches(data.reference_analysis.extracted_palette_hex);
        setUploadNotice(data.reference_analysis.note);
      } else {
        setSwatches([]);
        setUploadNotice(
          "Reference image loaded locally. Connect your creative backend to extract palette and layout heuristics."
        );
      }

      if (window.location.pathname !== "/") {
        router.push("/#create-composer");
      } else {
        const el = document.getElementById("create-composer");
        el?.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    };
    reader.readAsDataURL(file);
  }

  return (
    <section className="border-y border-[#e6e2d8] bg-[#f2efe9]/70 py-14 sm:py-20">
      <div className="mx-auto max-w-[1320px] px-4 sm:px-6 lg:px-8">
        <div className="grid items-center gap-10 lg:grid-cols-[0.9fr_1.1fr] lg:gap-14">
          {/* Editorial Copy & Reference Upload CTA */}
          <div>
            <span className="inline-block rounded-lg bg-[#FF765F] px-3 py-1 font-ui text-xs font-semibold text-[#171717]">
              Make It Mine
            </span>
            <h2 className="font-display mt-4 text-3xl font-bold tracking-[-0.03em] text-[#171717] sm:text-5xl sm:leading-[1.06]">
              Seen a design you love?{" "}
              <span className="font-serif-accent font-medium italic">Make it yours.</span>
            </h2>
            <p className="font-ui mt-4 max-w-lg text-base leading-relaxed text-[#5c5852]">
              Bring any poster or layout that caught your eye alongside your own photo. TRENDORA
              builds an original composition inspired by its palette, spacing, and balance—while
              keeping your face and words completely yours.
            </p>

            <div className="mt-7 flex flex-wrap items-center gap-3">
              <input
                ref={fileRef}
                type="file"
                accept="image/png,image/jpeg,image/webp"
                className="hidden"
                onChange={handleReferencePicked}
              />
              <button
                type="button"
                onClick={() => fileRef.current?.click()}
                className="inline-flex items-center gap-2 rounded-xl bg-[#171717] px-5 py-3 text-sm font-semibold text-[#fafaf7] transition-colors hover:bg-[#3455DB]"
              >
                <Upload className="h-4 w-4" aria-hidden="true" />
                <span>Upload a reference</span>
              </button>
              <span className="font-ui text-xs text-[#5c5852]">
                Original layouts only — never copies logos or watermarks.
              </span>
            </div>

            {uploadNotice ? (
              <div
                role="status"
                className="mt-4 rounded-xl border border-[#e6e2d8] bg-white px-4 py-3 text-xs font-medium text-[#171717]"
              >
                <p>{uploadNotice}</p>
                {swatches.length > 0 ? (
                  <div className="mt-2.5 flex items-center gap-2">
                    <span className="text-[11px] text-[#5c5852]">Extracted palette:</span>
                    {swatches.map((hex) => (
                      <span
                        key={hex}
                        title={hex}
                        className="h-5 w-5 rounded-full border border-black/15"
                        style={{ backgroundColor: hex }}
                      />
                    ))}
                  </div>
                ) : null}
              </div>
            ) : null}
          </div>

          {/* Visual 3-Part Equation: Reference + Your Photo = Personalized Creative */}
          <div className="grid grid-cols-1 items-center gap-3 sm:grid-cols-[1fr_auto_0.86fr_auto_1fr] sm:gap-2.5">
            {/* 1. Reference Design */}
            <div className="overflow-hidden rounded-2xl border border-[#e6e2d8] bg-white p-2">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/creatives/gallery/make_it_mine_reference.jpg"
                alt="Reference editorial design example"
                loading="lazy"
                className="aspect-[4/5] w-full rounded-xl object-cover"
              />
              <p className="mt-2 px-1 pb-0.5 font-ui text-xs font-semibold text-[#171717]">
                Reference design
              </p>
            </div>

            <div className="flex justify-center py-1 text-[#5c5852]" aria-hidden="true">
              <span className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-white border border-[#e6e2d8]">
                <Plus className="h-4 w-4" />
              </span>
            </div>

            {/* 2. Your Photo */}
            <div className="overflow-hidden rounded-2xl border border-[#e6e2d8] bg-white p-2">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/creatives/sources/user_sample_portrait.jpg"
                alt="Sample user portrait photograph"
                loading="lazy"
                className="aspect-[3/4] w-full rounded-xl object-cover"
              />
              <p className="mt-2 px-1 pb-0.5 font-ui text-xs font-semibold text-[#171717]">
                Your photo
              </p>
            </div>

            <div className="flex justify-center py-1 text-[#171717]" aria-hidden="true">
              <span className="inline-flex h-8 w-8 items-center justify-center rounded-full bg-[#F6DF85] border border-[#171717]/15">
                <Equal className="h-4 w-4" />
              </span>
            </div>

            {/* 3. Personalized Result */}
            <div className="overflow-hidden rounded-2xl border-2 border-[#171717] bg-white p-2 shadow-sm">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/creatives/gallery/make_it_mine_result.jpg"
                alt="Personalized creative result combining reference aesthetic with user portrait"
                loading="lazy"
                className="aspect-[4/5] w-full rounded-xl object-cover"
              />
              <p className="mt-2 px-1 pb-0.5 font-ui text-xs font-semibold text-[#3455DB]">
                Your personalized creative
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
