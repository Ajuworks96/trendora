export type TrendingCategory =
  | "All"
  | "Cinematic portraits"
  | "Magazine covers"
  | "Vintage photo stories"
  | "Malayalam typography"
  | "Romantic stories"
  | "Minimal luxury"
  | "Scrapbook designs"
  | "Bold editorial posters"
  | "Personal branding"
  | "Product campaigns"
  | "Birthday wishes"
  | "Travel memories";

export const TRENDING_CATEGORIES: TrendingCategory[] = [
  "All",
  "Cinematic portraits",
  "Magazine covers",
  "Vintage photo stories",
  "Malayalam typography",
  "Romantic stories",
  "Minimal luxury",
  "Scrapbook designs",
  "Bold editorial posters",
  "Personal branding",
  "Product campaigns",
  "Birthday wishes",
  "Travel memories",
];

export interface CuratedCreativeItem {
  id: string;
  styleName: string;
  category: Exclude<TrendingCategory, "All">;
  imageSrc: string;
  width: number;
  height: number;
  aspectClass: string;
  recommendedFormatKey: string;
  accentHex: string;
  samplePrompt: string;
  moodNote: string;
}

export const CURATED_CREATIVES: CuratedCreativeItem[] = [
  {
    id: "atelier-cover",
    styleName: "Atelier Cover",
    category: "Magazine covers",
    imageSrc: "/creatives/gallery/02_magazine_cover.jpg",
    width: 720,
    height: 900,
    aspectClass: "aspect-[4/5]",
    recommendedFormatKey: "instagram_portrait",
    accentHex: "#FF765F",
    samplePrompt: "Make my photo look like a modern fashion magazine cover.",
    moodNote: "Editorial serif masthead paired with bold coral headline badges.",
  },
  {
    id: "quiet-frame-mono",
    styleName: "Act II Cinema",
    category: "Cinematic portraits",
    imageSrc: "/creatives/gallery/01_cinematic_portrait.jpg",
    width: 720,
    height: 1280,
    aspectClass: "aspect-[9/16]",
    recommendedFormatKey: "instagram_story",
    accentHex: "#F6DF85",
    samplePrompt: "Create a moody black-and-white cinema Instagram story from my portrait.",
    moodNote: "35mm monochrome contrast with warm butter-yellow italic subtitle.",
  },
  {
    id: "pulari-malayalam",
    styleName: "Pulari Editorial",
    category: "Malayalam typography",
    imageSrc: "/creatives/gallery/04_malayalam_typography.jpg",
    width: 720,
    height: 900,
    aspectClass: "aspect-[4/5]",
    recommendedFormatKey: "instagram_portrait",
    accentHex: "#F6DF85",
    samplePrompt: "Create an uplifting Malayalam quote post about hope: പ്രതീക്ഷയുടെ പുതിയ പുലരി",
    moodNote: "Butter-yellow print poster featuring expressive Gayathri & Manjari Malayalam type.",
  },
  {
    id: "solstice-parfum",
    styleName: "Solstice Campaign",
    category: "Product campaigns",
    imageSrc: "/creatives/gallery/10_product_campaign.jpg",
    width: 720,
    height: 900,
    aspectClass: "aspect-[4/5]",
    recommendedFormatKey: "instagram_portrait",
    accentHex: "#F6DF85",
    samplePrompt: "Turn this product photo into a luxury perfume advertisement with price ₹2,450.",
    moodNote: "Warm sunlit travertine studio aesthetic with crisp product badge.",
  },
  {
    id: "coastal-scrapbook",
    styleName: "Coastal Polaroid",
    category: "Scrapbook designs",
    imageSrc: "/creatives/gallery/07_scrapbook_design.jpg",
    width: 720,
    height: 900,
    aspectClass: "aspect-[4/5]",
    recommendedFormatKey: "instagram_portrait",
    accentHex: "#DDD6FE",
    samplePrompt: "Create a lavender scrapbook memory post in Malayalam: കടൽത്തീരത്തെ സായാഹ്നങ്ങൾ",
    moodNote: "Tactile taped film print over soft lavender paper with fresh green tag.",
  },
  {
    id: "birthday-meera",
    styleName: "Candlelight Wish",
    category: "Birthday wishes",
    imageSrc: "/creatives/gallery/11_birthday_wishes.jpg",
    width: 720,
    height: 1280,
    aspectClass: "aspect-[9/16]",
    recommendedFormatKey: "instagram_story",
    accentHex: "#F6DF85",
    samplePrompt: "Design a warm Malayalam birthday story for my best friend Meera: ജന്മദിനാശംസകൾ മീര",
    moodNote: "Golden evening warmth with festive Malayalam display lettering.",
  },
  {
    id: "swiss-cobalt",
    styleName: "Swiss Cobalt",
    category: "Bold editorial posters",
    imageSrc: "/creatives/gallery/08_bold_editorial_poster.jpg",
    width: 720,
    height: 900,
    aspectClass: "aspect-[4/5]",
    recommendedFormatKey: "instagram_portrait",
    accentHex: "#3455DB",
    samplePrompt: "Create a bold cobalt blue graphic poster with mixed English and Malayalam copy.",
    moodNote: "Electric cobalt grid with coral circle accent and high-impact grotesk type.",
  },
  {
    id: "arjun-spotlight",
    styleName: "Creator Split",
    category: "Personal branding",
    imageSrc: "/creatives/gallery/09_personal_branding.jpg",
    width: 720,
    height: 720,
    aspectClass: "aspect-square",
    recommendedFormatKey: "instagram_square",
    accentHex: "#B8DDAD",
    samplePrompt: "Create a clean personal branding square post using my studio headshot.",
    moodNote: "Split portrait frame with fresh green spotlight tag and clean handle.",
  },
  {
    id: "highland-mist",
    styleName: "Highland Postcard",
    category: "Travel memories",
    imageSrc: "/creatives/gallery/12_travel_memories.jpg",
    width: 720,
    height: 1280,
    aspectClass: "aspect-[9/16]",
    recommendedFormatKey: "instagram_story",
    accentHex: "#B8DDAD",
    samplePrompt: "Create a Kerala Western Ghats travel story with morning mist vibe.",
    moodNote: "Fresh green highland palette with crisp timestamp and wide display header.",
  },
  {
    id: "portra-munnar",
    styleName: "Portra 24A",
    category: "Vintage photo stories",
    imageSrc: "/creatives/gallery/03_vintage_photo_story.jpg",
    width: 720,
    height: 1280,
    aspectClass: "aspect-[9/16]",
    recommendedFormatKey: "whatsapp_status",
    accentHex: "#F6DF85",
    samplePrompt: "Turn my travel photo into a 35mm vintage film WhatsApp status with date stamp.",
    moodNote: "Analog cream contact frame with amber date stamp and quiet serif note.",
  },
  {
    id: "golden-dusk-love",
    styleName: "Golden Dusk",
    category: "Romantic stories",
    imageSrc: "/creatives/gallery/05_romantic_story.jpg",
    width: 720,
    height: 1280,
    aspectClass: "aspect-[9/16]",
    recommendedFormatKey: "instagram_story",
    accentHex: "#DDD6FE",
    samplePrompt: "Create a romantic golden-hour story in Malayalam: നിന്നോടൊപ്പം ഓരോ നിമിഷവും",
    moodNote: "Soft lavender accent paired with poetic Manjari Malayalam lettering.",
  },
  {
    id: "quiet-ceramics",
    styleName: "Quiet Ivory",
    category: "Minimal luxury",
    imageSrc: "/creatives/gallery/06_minimal_luxury.jpg",
    width: 720,
    height: 720,
    aspectClass: "aspect-square",
    recommendedFormatKey: "instagram_square",
    accentHex: "#E8E3D9",
    samplePrompt: "Minimal warm ivory luxury square post for an artisanal coffee studio.",
    moodNote: "Architectural negative space with refined serif title and studio footer.",
  },
];

export interface QuickCategoryShortcut {
  id: string;
  label: string;
  sublabel: string;
  formatKey: string;
  accentBg: string;
  thumbSrc?: string;
  aspectHint: "story" | "post" | "square";
  prompt: string;
}

export const QUICK_CATEGORIES: QuickCategoryShortcut[] = [
  {
    id: "ig-story",
    label: "Instagram Story",
    sublabel: "9:16 vertical",
    formatKey: "instagram_story",
    accentBg: "#DDD6FE",
    thumbSrc: "/creatives/gallery/01_cinematic_portrait.jpg",
    aspectHint: "story",
    prompt: "Create a cinematic Instagram story about chasing quiet mornings.",
  },
  {
    id: "ig-post",
    label: "Instagram Post",
    sublabel: "4:5 portrait",
    formatKey: "instagram_portrait",
    accentBg: "#FF765F",
    thumbSrc: "/creatives/gallery/02_magazine_cover.jpg",
    aspectHint: "post",
    prompt: "Make my photo look like a crisp editorial Instagram portrait post.",
  },
  {
    id: "wa-status",
    label: "WhatsApp Status",
    sublabel: "9:16 shareable",
    formatKey: "whatsapp_status",
    accentBg: "#B8DDAD",
    thumbSrc: "/creatives/gallery/03_vintage_photo_story.jpg",
    aspectHint: "story",
    prompt: "Create a warm minimal WhatsApp status about friendship in Manglish.",
  },
  {
    id: "photo-edit",
    label: "Photo Edit",
    sublabel: "Keep real face",
    formatKey: "instagram_portrait",
    accentBg: "#F6DF85",
    thumbSrc: "/creatives/sources/user_sample_portrait.jpg",
    aspectHint: "post",
    prompt: "Frame my uploaded photo as a sunlit studio poster without changing my face.",
  },
  {
    id: "birthday",
    label: "Birthday",
    sublabel: "Wishes & cards",
    formatKey: "instagram_story",
    accentBg: "#F6DF85",
    thumbSrc: "/creatives/gallery/11_birthday_wishes.jpg",
    aspectHint: "story",
    prompt: "Design a celebratory birthday wish story in Malayalam: ജന്മദിനാശംസകൾ",
  },
  {
    id: "business-poster",
    label: "Business Poster",
    sublabel: "Offers & ads",
    formatKey: "instagram_portrait",
    accentBg: "#3455DB",
    thumbSrc: "/creatives/gallery/10_product_campaign.jpg",
    aspectHint: "post",
    prompt: "Turn this product photo into a premium advertisement poster.",
  },
  {
    id: "quotes",
    label: "Quotes",
    sublabel: "Malayalam & EN",
    formatKey: "instagram_portrait",
    accentBg: "#DDD6FE",
    thumbSrc: "/creatives/gallery/04_malayalam_typography.jpg",
    aspectHint: "post",
    prompt: "Create a Malayalam quote post about hope: പ്രതീക്ഷയുടെ പുതിയ പുലരി",
  },
  {
    id: "reel-cover",
    label: "Reel Cover",
    sublabel: "Grid-safe 9:16",
    formatKey: "reel_cover",
    accentBg: "#B8DDAD",
    thumbSrc: "/creatives/gallery/12_travel_memories.jpg",
    aspectHint: "story",
    prompt: "Create a travel Reel cover with bold title safe in the center 1:1 grid.",
  },
];

export interface MomentCollection {
  id: string;
  title: string;
  tagline: string;
  imageSrc: string;
  accentBg: string;
  suggestedFormatKey: string;
  suggestedStyleId: string;
  prompt: string;
}

export const MOMENT_COLLECTIONS: MomentCollection[] = [
  {
    id: "love",
    title: "Love & relationships",
    tagline: "Soft golden hour stories & Malayalam notes",
    imageSrc: "/creatives/gallery/05_romantic_story.jpg",
    accentBg: "#DDD6FE",
    suggestedFormatKey: "instagram_story",
    suggestedStyleId: "golden-dusk-love",
    prompt: "Create a romantic anniversary story using my photo: നിന്നോടൊപ്പം ഓരോ നിമിഷവും",
  },
  {
    id: "birthday",
    title: "Birthday & celebrations",
    tagline: "Warm wishes people actually save",
    imageSrc: "/creatives/gallery/11_birthday_wishes.jpg",
    accentBg: "#F6DF85",
    suggestedFormatKey: "instagram_story",
    suggestedStyleId: "birthday-meera",
    prompt: "Design a birthday story for my best friend using our photo without changing faces.",
  },
  {
    id: "memories",
    title: "Memories",
    tagline: "Taped Polaroids & analog keepsakes",
    imageSrc: "/creatives/gallery/07_scrapbook_design.jpg",
    accentBg: "#DDD6FE",
    suggestedFormatKey: "instagram_portrait",
    suggestedStyleId: "coastal-scrapbook",
    prompt: "Create a nostalgic scrapbook collage post from my weekend photos.",
  },
  {
    id: "travel",
    title: "Travel",
    tagline: "Postcards from misty hills & highways",
    imageSrc: "/creatives/gallery/12_travel_memories.jpg",
    accentBg: "#B8DDAD",
    suggestedFormatKey: "instagram_story",
    suggestedStyleId: "highland-mist",
    prompt: "Create a Kerala hill-station travel Instagram story with sunrise energy.",
  },
  {
    id: "branding",
    title: "Personal branding",
    tagline: "Clean intros for creators & founders",
    imageSrc: "/creatives/gallery/09_personal_branding.jpg",
    accentBg: "#B8DDAD",
    suggestedFormatKey: "instagram_square",
    suggestedStyleId: "arjun-spotlight",
    prompt: "Create a clean personal branding square post introducing my studio work.",
  },
  {
    id: "friendship",
    title: "Friendship",
    tagline: "Effortless Manglish & chill vibes",
    imageSrc: "/creatives/gallery/03_vintage_photo_story.jpg",
    accentBg: "#F6DF85",
    suggestedFormatKey: "whatsapp_status",
    suggestedStyleId: "portra-munnar",
    prompt: "Create a warm vintage friendship WhatsApp status in Manglish.",
  },
  {
    id: "motivation",
    title: "Motivation",
    tagline: "Bold bilingual typography that lands",
    imageSrc: "/creatives/gallery/04_malayalam_typography.jpg",
    accentBg: "#F6DF85",
    suggestedFormatKey: "instagram_portrait",
    suggestedStyleId: "pulari-malayalam",
    prompt: "Create a Malayalam morning motivation post about starting fresh.",
  },
  {
    id: "business",
    title: "Business promotions",
    tagline: "Studio product campaigns & clear pricing",
    imageSrc: "/creatives/gallery/10_product_campaign.jpg",
    accentBg: "#FF765F",
    suggestedFormatKey: "instagram_portrait",
    suggestedStyleId: "solstice-parfum",
    prompt: "Create a minimalist luxury product promotion poster with offer price.",
  },
  {
    id: "fashion",
    title: "Fashion",
    tagline: "Magazine-grade cover framing",
    imageSrc: "/creatives/gallery/02_magazine_cover.jpg",
    accentBg: "#FF765F",
    suggestedFormatKey: "instagram_portrait",
    suggestedStyleId: "atelier-cover",
    prompt: "Make my outfit photo look like a high-fashion editorial magazine cover.",
  },
  {
    id: "moods",
    title: "Daily moods",
    tagline: "Quiet cinema & slow mornings",
    imageSrc: "/creatives/gallery/06_minimal_luxury.jpg",
    accentBg: "#DDD6FE",
    suggestedFormatKey: "instagram_square",
    suggestedStyleId: "quiet-ceramics",
    prompt: "Create a quiet minimalist square post for a rainy evening coffee mood.",
  },
];

export const SURPRISE_PROMPTS: { prompt: string; formatKey: string; styleId: string }[] = [
  {
    prompt: "Make my photo look like an autumn Atelier magazine cover.",
    formatKey: "instagram_portrait",
    styleId: "atelier-cover",
  },
  {
    prompt: "Create a Malayalam hope story: പ്രതീക്ഷയുടെ പുതിയ പുലരി",
    formatKey: "instagram_story",
    styleId: "pulari-malayalam",
  },
  {
    prompt: "Turn my coffee studio shot into a warm minimalist luxury square post.",
    formatKey: "instagram_square",
    styleId: "quiet-ceramics",
  },
  {
    prompt: "Design a cobalt blue bold poster: CREATE WITHOUT LIMITS • നിങ്ങളുടെ ആശയങ്ങൾക്ക് പുതിയ രൂപം",
    formatKey: "instagram_portrait",
    styleId: "swiss-cobalt",
  },
  {
    prompt: "Frame my Fort Kochi photo as a sunlit scrapbook diary page.",
    formatKey: "instagram_portrait",
    styleId: "coastal-scrapbook",
  },
];
