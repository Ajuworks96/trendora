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

// --- Milestone 03: Styles, Assets, Reference Analysis, and Creative Document v1.0.0 ---

export interface StyleImageTreatment {
  preset:
    | "warm_editorial"
    | "cinematic_noir"
    | "portra_film"
    | "highland_fresh"
    | "soft_romantic"
    | "studio_clean";
  grayscale: boolean;
  contrast: number;
  brightness: number;
  saturation: number;
  vignette: number;
}

export interface CuratedStyleDefinition {
  style_id: string;
  name: string;
  category: string;
  description: string;
  typography_rules: {
    latin_display: string;
    latin_body: string;
    malayalam_display: string;
    malayalam_body: string;
    headline_weight: number;
    display_tracking_em: number;
  };
  color_palette_rules: {
    background_hex: string;
    surface_hex: string;
    text_primary_hex: string;
    text_secondary_hex: string;
    accent_hex: string;
    polarity: "dark" | "light" | "vibrant" | "warm_neutral";
  };
  composition_constraints: {
    min_negative_space_pct: number;
    max_decorative_layers: number;
    require_scrim_over_photo: boolean;
    prefer_letterbox: boolean;
  };
  layout_possibilities: string[];
  image_treatment: StyleImageTreatment;
  spacing_rules: {
    min_gutter_px: number;
    inner_padding_px: number;
    line_height_ml: number;
    line_height_latin: number;
  };
  suitable_categories: string[];
}

export interface StylesResponse {
  schema_version: string;
  source: string;
  styles: CuratedStyleDefinition[];
}

export interface NormalizedBox {
  x: number;
  y: number;
  width: number;
  height: number;
  confidence: number;
  source: "heuristic_portrait" | "user_confirmed" | "vision_provider";
}

export interface ReferenceAnalysisResult {
  provider: "heuristic_cv" | "ollama_vlm";
  note: string;
  extracted_palette_hex: string[];
  recommended_background_hex: string;
  recommended_surface_hex: string;
  recommended_text_primary_hex: string;
  recommended_text_secondary_hex: string;
  recommended_accent_hex: string;
  brightness_polarity: "dark" | "light" | "warm_neutral" | "vibrant";
  aspect_ratio: number;
  dominant_visual_zone: "top" | "bottom" | "left" | "right" | "center" | "balanced";
  suggested_composition: string;
}

export interface AssetUploadResponse {
  asset_id: string;
  asset_type: "user_photo" | "reference_design";
  mime_type: string;
  width: number;
  height: number;
  byte_size: number;
  sha256: string;
  preview_url: string;
  exif_stripped: boolean;
  consent_for_training: boolean;
  face_boxes_normalized: NormalizedBox[];
  low_resolution_warning: boolean;
  reference_analysis: ReferenceAnalysisResult | null;
}

export interface PositionPx {
  x: number;
  y: number;
}

export interface DimensionsPx {
  width: number;
  height: number;
}

export interface LayerTransform {
  rotation_deg: number;
  scale_x: number;
  scale_y: number;
}

export interface LayerContentLock {
  locked: boolean;
  reason?: string | null;
  locked_string_nfc?: string | null;
  preserve_case?: boolean;
}

export interface LayerBase {
  layer_id: string;
  z_index: number;
  group_id?: string | null;
  position: PositionPx;
  dimensions: DimensionsPx;
  alignment: "left" | "center" | "right";
  opacity: number;
  transform: LayerTransform;
  content_lock: LayerContentLock;
}

export interface ImageLayer extends LayerBase {
  type: "image";
  asset_id: string | null;
  image_url: string | null;
  crop: {
    mode: "face_safe_cover" | "center_cover" | "contain";
    focal_point: PositionPx;
  };
  mask: {
    shape: "rectangle" | "rounded" | "arch_top" | "oval" | "polaroid";
    border_radius_px: number;
  };
  treatment: StyleImageTreatment;
}

export interface GradientLayer extends LayerBase {
  type: "gradient";
  gradient: {
    kind: "linear" | "radial";
    angle_deg: number;
    stops: string[];
  };
}

export interface StrokeSpec {
  color: string;
  width_px: number;
}

export interface ShapeLayer extends LayerBase {
  type: "shape";
  shape: "rectangle" | "pill" | "circle" | "arch";
  fill: string;
  stroke: StrokeSpec | null;
  border_radius_px: number;
}

export interface FrameLayer extends LayerBase {
  type: "frame";
  shape: "rectangle" | "arch_top" | "polaroid";
  fill: string;
  stroke: StrokeSpec;
  border_radius_px: number;
}

export interface DecorativeLayer extends LayerBase {
  type: "decorative";
  motif: "hairline_rule" | "tape_strip" | "corner_mark" | "dot_accent";
  fill: string;
  border_radius_px: number;
}

export interface TextLayerTypography {
  font_family: string;
  fallback_families: string[];
  font_size_px: number;
  font_weight: number;
  line_height: number;
  letter_spacing_em: number;
  color: string;
  text_align: "left" | "center" | "right";
}

export interface TextLayer extends LayerBase {
  type: "text";
  role: "eyebrow" | "headline" | "supporting_text" | "footer_badge";
  text: string;
  wrapped_lines: string[];
  estimated_text_height_px: number;
  typography: TextLayerTypography;
}

export type CreativeLayer =
  | ImageLayer
  | GradientLayer
  | ShapeLayer
  | FrameLayer
  | DecorativeLayer
  | TextLayer;

export interface DocumentValidationChecks {
  schema_valid: boolean;
  resolution_exact: boolean;
  safe_area_compliant: boolean;
  no_text_group_overlaps: boolean;
  no_text_overflow: boolean;
  text_lock_verified: boolean;
  face_avoidance_verified: boolean;
  reel_grid_crop_verified: boolean;
  fonts_verified: boolean;
  fonts_loaded: boolean;
  required_content_present: boolean;
  estimated_text_fit: boolean;
  contrast_min_ratio: number | null;
}

export interface DocumentValidationResults {
  passed: boolean;
  stage: "layout_engine_m3" | "quality_inspector_m4";
  attempts_used: number;
  checks: DocumentValidationChecks;
  warnings: string[];
}

export interface CreativeDocument {
  schema_version: "1.0.0";
  document_id: string;
  request_id: string;
  variation_index: 1 | 2 | 3;
  variation_strategy: "editorial_clarity" | "visual_storyteller" | "bold_poster";
  design_rationale: string;
  canvas: {
    format_key: string;
    width: number;
    height: number;
    unit: "px";
    background: {
      type: "solid" | "linear_gradient";
      colors: string[];
      angle_deg: number;
    };
    safe_area: SafeAreaSpec;
  };
  design_category: string;
  language: {
    primary: "en" | "ml" | "manglish" | "mixed";
    scripts_detected: string[];
    is_code_mixed: boolean;
  };
  style_config: {
    style_id: string;
    composition_family: string;
    palette: {
      primary_bg: string;
      surface: string;
      text_primary: string;
      text_secondary: string;
      accent: string;
    };
    font_pairing: {
      display: string;
      body: string;
      latin_fallback: string;
    };
  };
  assets: Array<{
    asset_id: string;
    role: "subject_photo" | "reference_design" | "procedural_backdrop";
    preserve_face: boolean;
    face_boxes_normalized: NormalizedBox[];
    original_width: number;
    original_height: number;
  }>;
  layers: CreativeLayer[];
  export_capabilities: {
    png: boolean;
    jpeg: boolean;
    svg: boolean;
    svg_disabled_reason: string | null;
    milestone_status: string;
  };
  validation_results: DocumentValidationResults;
}

export interface ComposeRequest {
  prompt: string;
  format_key?: string;
  style_id?: string | null;
  exact_text?: string | null;
  text_lock?: "auto" | "force" | "off";
  photo_asset_id?: string | null;
  reference_asset_id?: string | null;
  has_user_photo?: boolean;
  has_reference_design?: boolean;
  preserve_face?: boolean;
}

export interface ComposeResponse {
  request_id: string;
  brief: CreativeBrief;
  variations: CreativeSpecification[];
  documents: CreativeDocument[];
  applied_style: CuratedStyleDefinition;
  reference_analysis: ReferenceAnalysisResult | null;
  requested_provider: "rules" | "ollama" | "auto";
  active_provider: "rules" | "ollama";
  persisted_to_db: boolean;
}

export interface ExportRequest {
  document: CreativeDocument;
  format: "png" | "jpeg" | "svg";
  locked_segments?: string[];
}

export interface ExportResponse {
  export_id: string;
  document_id: string;
  format: "png" | "jpeg" | "svg";
  mime_type: string;
  width: number;
  height: number;
  byte_size: number;
  download_url: string;
  preview_url: string;
  validation_results: DocumentValidationResults;
  repaired_document: CreativeDocument;
  persisted_to_db: boolean;
}
