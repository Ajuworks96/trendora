const CURATED_STYLE_CATEGORIES = [
  { name: "Cinematic", focus: "Dramatic contrast, letterbox framing, cool shadows" },
  { name: "Minimal Luxury", focus: "Warm ivory, generous negative space, crisp serifs" },
  { name: "Editorial", focus: "Magazine grid hierarchy, eyebrow tags, hairline rules" },
  { name: "Retro Film", focus: "35mm frame borders, lifted matte blacks, warm amber" },
  { name: "Magazine Cover", focus: "Top masthead safe zone with portrait integration" },
  { name: "Scrapbook", focus: "Tactile layered cards, gentle angles, soft paper tone" },
  { name: "Modern Typography", focus: "Type-as-hero geometric scale contrast" },
  { name: "Malayalam Quotes", focus: "Calm ink grounds paired with Gayathri & Manjari" },
  { name: "Romantic", focus: "Arched portrait masks, warm glow, soft rose & cream" },
  { name: "Birthday", focus: "Celebratory editorial badge with face-safe portrait" },
  { name: "Travel", focus: "Location eyebrow, crisp outdoor tones, wide margins" },
  { name: "Fashion", focus: "Full-bleed portrait with stark minimalist typography" },
  { name: "Product Advertising", focus: "Dedicated focal product zone with price/CTA lock" },
  { name: "Personal Branding", focus: "Balanced headshot split with clear role & handle" },
  { name: "Business Promotion", focus: "Three-tier offer hierarchy with protected phone/URL" },
  { name: "Nostalgia", focus: "Analog faded palette, bordered memory frame" },
];

export default function StylesPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-14">
      <p className="font-grotesk text-xs font-semibold tracking-[0.14em] text-[#a64329] uppercase">
        Curated Design System (Scheduled Activation: Milestone 03 / 05)
      </p>
      <h1 className="font-editorial mt-2 text-3xl font-semibold text-[#141311] sm:text-4xl">
        Trending Styles Directory
      </h1>
      <p className="mt-3 max-w-2xl text-sm leading-relaxed text-[#5a564e]">
        Sixteen manually curated style rulesets defining typography pairings, color psychology,
        spacing ratios, and image treatments. Live visual preview generation activates after
        Milestones 03 and 04.
      </p>

      <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {CURATED_STYLE_CATEGORIES.map((style, idx) => (
          <div key={style.name} className="border border-[#dbd5c9] bg-white p-5">
            <span className="font-grotesk text-[11px] font-semibold tracking-[0.1em] text-[#8b857a]">
              {String(idx + 1).padStart(2, "0")}
            </span>
            <h2 className="font-editorial mt-1.5 text-lg font-medium text-[#141311]">
              {style.name}
            </h2>
            <p className="mt-2 text-xs leading-relaxed text-[#5a564e]">{style.focus}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
