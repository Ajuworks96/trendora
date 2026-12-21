export interface GridCropBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface SafeAreaSpec {
  top: number;
  right: number;
  bottom: number;
  left: number;
  grid_crop_box: GridCropBox | null;
}

export interface OutputFormatSpec {
  key: string;
  label: string;
  width: number;
  height: number;
  aspect_ratio: string;
  safe_area: SafeAreaSpec;
  notes: string;
}

export interface FormatsResponse {
  schema_version: string;
  formats: OutputFormatSpec[];
}

export interface EngineStatus {
  id: string;
  name: string;
  milestone: string;
  status: "ready" | "foundation_only" | "scheduled";
}

export interface HealthResponse {
  status: "ok" | "degraded";
  service: string;
  version: string;
  environment: string;
  vps_profile: string;
  db_ok: boolean;
  db_latency_ms: number;
  db_error: string | null;
  storage_writable: boolean;
  fonts_verified_count: number;
  fonts_expected_count: number;
}

export interface CapabilitiesResponse {
  app_name: string;
  version: string;
  vps_profile: string;
  resource_limits: Record<string, number>;
  llm_configured_provider: "rules" | "ollama" | "auto";
  llm_active_mode: "rules" | "ollama";
  ollama_reachable: boolean;
  ollama_model: string | null;
  vision_mode: "heuristic_cv" | "ollama_vlm";
  image_generation_mode: "disabled";
  rembg_enabled: boolean;
  max_upload_mb: number;
  retention_hours: Record<string, number>;
  supported_formats: OutputFormatSpec[];
  bundled_fonts_count: number;
  engines: EngineStatus[];
}

export interface FontFileEntry {
  filename: string;
  relative_path: string;
  bytes: number;
  sha256: string;
  variable: boolean;
  present_on_disk: boolean;
}

export interface FontFamilyInfo {
  slug: string;
  family: string;
  scripts: string[];
  license: string;
  license_verified: boolean;
  files: FontFileEntry[];
}

export interface FontsResponse {
  license_standard: string;
  families: FontFamilyInfo[];
}

export interface ProtectedEntities {
  phones: string[];
  prices: string[];
  urls: string[];
  handles: string[];
  names: string[];
}

export interface TextLockSpec {
  enabled: boolean;
  mode: "auto" | "forced" | "off";
  locked_segments: string[];
  protected_entities: ProtectedEntities;
}

export interface CreativeBrief {
  prompt_raw: string;
  intent: string;
  category: string;
  language: "en" | "ml" | "manglish" | "mixed";
  scripts_detected: string[];
  emotional_tone: string;
  target_platform: "instagram" | "whatsapp" | "general";
  output_format: string;
  visual_style_id: string;
  color_preferences: string[];
  has_user_photo: boolean;
  has_reference_design: boolean;
  face_preservation_required: boolean;
  text_lock: TextLockSpec;
  extracted_copy: Record<string, string>;
  intelligence_provider: "rules" | "ollama";
  safety_blocked: boolean;
  safety_reason: string | null;
}

export interface TypographyDirection {
  display_font: string;
  body_font: string;
  latin_companion: string;
  headline_scale_ratio: number;
  line_height_display: number;
  line_height_body: number;
  alignment: "left" | "center" | "right";
}

export interface ColorDirection {
  palette_name: string;
  background_hex: string;
  surface_hex: string;
  text_primary_hex: string;
  text_secondary_hex: string;
  accent_hex: string;
  scrim_needed: boolean;
  polarity: "dark" | "light" | "vibrant" | "warm_neutral";
}

export interface HierarchyPlan {
  primary_focal_point: string;
  composition_type: string;
  negative_space_target_pct: number;
  image_placement: string;
  visual_balance: string;
  brand_positioning: string;
}

export interface CopyContent {
  eyebrow: string | null;
  headline: string;
  supporting_text: string | null;
  footer_badge: string | null;
  text_lock_verified: boolean;
}

export interface CreativeSpecification {
  variation_index: 1 | 2 | 3;
  variation_strategy: "editorial_clarity" | "visual_storyteller" | "bold_poster";
  design_rationale: string;
  category: string;
  output_format: string;
  language: "en" | "ml" | "manglish" | "mixed";
  typography: TypographyDirection;
  colors: ColorDirection;
  hierarchy: HierarchyPlan;
  copy: CopyContent;
  face_preservation_required: boolean;
}

export interface IntelligenceAnalyzeRequest {
  prompt: string;
  format_key?: string;
  style_id?: string | null;
  exact_text?: string | null;
  text_lock?: "auto" | "force" | "off";
  has_user_photo?: boolean;
  has_reference_design?: boolean;
  preserve_face?: boolean;
}

export interface IntelligenceAnalyzeResponse {
  brief: CreativeBrief;
  variations: CreativeSpecification[];
  requested_provider: "rules" | "ollama" | "auto";
  active_provider: "rules" | "ollama";
}
