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
