"use client";

import { useCreations } from "@/components/CreationsContext";
import { QUICK_CATEGORIES } from "@/data/curatedCreatives";

export function QuickCategories() {
  const { draft, applyComposerPreset } = useCreations();

  function handleSelect(item: (typeof QUICK_CATEGORIES)[number]) {
    applyComposerPreset({
      prompt: item.prompt,
      formatKey: item.formatKey,
      styleId: item.id,
      styleName: item.label,
    });
    const input = document.getElementById("hero-creative-prompt");
    input?.focus();
  }

  return (
    <section
      aria-label="Quick create categories"
      className="mx-auto max-w-4xl px-4 pb-10 sm:px-6 lg:px-8"
    >
      <div className="flex items-center gap-2.5 overflow-x-auto pb-2 no-scrollbar lg:flex-wrap lg:justify-center lg:overflow-visible">
        {QUICK_CATEGORIES.map((item, idx) => {
          const isSelected = draft.styleId === item.id;
          const isColorPill = idx === 2 || idx === 3 || idx === 6 || idx === 7;

          if (isColorPill) {
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => handleSelect(item)}
                className={`group shrink-0 inline-flex items-center gap-2.5 rounded-full border px-4 py-2.5 text-left transition-all ${
                  isSelected
                    ? "border-[#171717] bg-[#171717] text-[#fafaf7]"
                    : "border-transparent text-[#171717] hover:-translate-y-0.5 hover:border-[#171717]"
                }`}
                style={
                  isSelected
                    ? undefined
                    : { backgroundColor: item.accentBg }
                }
              >
                {item.thumbSrc ? (
                  /* eslint-disable-next-line @next/next/no-img-element */
                  <img
                    src={item.thumbSrc}
                    alt=""
                    className="h-6 w-6 rounded-full object-cover ring-1 ring-black/10"
                  />
                ) : null}
                <span className="font-ui text-xs font-semibold sm:text-sm">{item.label}</span>
              </button>
            );
          }

          return (
            <button
              key={item.id}
              type="button"
              onClick={() => handleSelect(item)}
              className={`group shrink-0 inline-flex items-center gap-3 rounded-xl border pr-4 pl-2 py-1.5 text-left transition-all ${
                isSelected
                  ? "border-[#171717] bg-[#171717] text-[#fafaf7]"
                  : "border-[#e6e2d8] bg-white text-[#171717] hover:-translate-y-0.5 hover:border-[#171717]"
              }`}
            >
              <div
                className={`overflow-hidden rounded-lg ${
                  item.aspectHint === "story" ? "h-10 w-8" : "h-9 w-9"
                }`}
                style={{ backgroundColor: item.accentBg }}
              >
                {item.thumbSrc ? (
                  /* eslint-disable-next-line @next/next/no-img-element */
                  <img
                    src={item.thumbSrc}
                    alt=""
                    className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                  />
                ) : null}
              </div>
              <div>
                <div className="font-ui text-xs font-semibold sm:text-sm">{item.label}</div>
                <div
                  className={`text-[11px] ${
                    isSelected ? "text-[#F6DF85]" : "text-[#5c5852]"
                  }`}
                >
                  {item.sublabel}
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
}
