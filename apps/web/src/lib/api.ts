import type {
  AssetUploadResponse,
  CapabilitiesResponse,
  ComposeRequest,
  ComposeResponse,
  ExportRequest,
  ExportResponse,
  FontsResponse,
  FormatsResponse,
  HealthResponse,
  IntelligenceAnalyzeRequest,
  IntelligenceAnalyzeResponse,
  StylesResponse,
} from "@/types/system";

export function resolveBaseUrl(): string {
  if (typeof window === "undefined") {
    return process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";
  }
  return process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";
}

export function resolveAssetUrl(pathOrUrl: string | null | undefined): string | null {
  if (!pathOrUrl) return null;
  if (pathOrUrl.startsWith("http://") || pathOrUrl.startsWith("https://") || pathOrUrl.startsWith("data:")) {
    return pathOrUrl;
  }
  return `${resolveBaseUrl()}${pathOrUrl.startsWith("/") ? "" : "/"}${pathOrUrl}`;
}

async function fetchApiJson<T>(path: string): Promise<T | null> {
  try {
    const res = await fetch(`${resolveBaseUrl()}${path}`, {
      cache: "no-store",
      headers: { Accept: "application/json" },
    });
    if (!res.ok) {
      return null;
    }
    return (await res.json()) as T;
  } catch {
    return null;
  }
}

export async function getHealth(): Promise<HealthResponse | null> {
  return fetchApiJson<HealthResponse>("/api/v1/health");
}

export async function getCapabilities(): Promise<CapabilitiesResponse | null> {
  return fetchApiJson<CapabilitiesResponse>("/api/v1/capabilities");
}

export async function getFormats(): Promise<FormatsResponse | null> {
  return fetchApiJson<FormatsResponse>("/api/v1/formats");
}

export async function getFonts(): Promise<FontsResponse | null> {
  return fetchApiJson<FontsResponse>("/api/v1/fonts");
}

export async function getCuratedStyles(): Promise<StylesResponse | null> {
  return fetchApiJson<StylesResponse>("/api/v1/styles");
}

async function extractErrorDetail(res: Response, fallback: string): Promise<string> {
  const errBody = (await res.json().catch(() => null)) as
    | { detail?: { message?: string } | string }
    | null;
  if (typeof errBody?.detail === "string") {
    return errBody.detail;
  }
  return errBody?.detail?.message || fallback;
}

export async function analyzeCreativePrompt(
  payload: IntelligenceAnalyzeRequest
): Promise<{ data: IntelligenceAnalyzeResponse | null; error: string | null }> {
  try {
    const res = await fetch(`${resolveBaseUrl()}/api/v1/intelligence/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      return { data: null, error: await extractErrorDetail(res, "Unable to analyze prompt right now.") };
    }
    const data = (await res.json()) as IntelligenceAnalyzeResponse;
    return { data, error: null };
  } catch {
    return { data: null, error: "Could not reach the creative intelligence API." };
  }
}

export async function uploadCreativeAsset(
  file: File,
  assetType: "user_photo" | "reference_design"
): Promise<{ data: AssetUploadResponse | null; error: string | null; unreachable?: boolean }> {
  try {
    const form = new FormData();
    form.append("asset_type", assetType);
    form.append("file", file);

    const res = await fetch(`${resolveBaseUrl()}/api/v1/assets/upload`, {
      method: "POST",
      body: form,
    });
    if (!res.ok) {
      return {
        data: null,
        error: await extractErrorDetail(res, "Upload failed image validation checks."),
      };
    }
    const data = (await res.json()) as AssetUploadResponse;
    return { data, error: null };
  } catch {
    return {
      data: null,
      error: "Creative server unreachable for file processing.",
      unreachable: true,
    };
  }
}

export async function deleteCreativeAsset(assetId: string): Promise<boolean> {
  try {
    const res = await fetch(`${resolveBaseUrl()}/api/v1/assets/${encodeURIComponent(assetId)}`, {
      method: "DELETE",
    });
    return res.ok;
  } catch {
    return false;
  }
}

export async function composeCreatives(
  payload: ComposeRequest
): Promise<{ data: ComposeResponse | null; error: string | null }> {
  try {
    const res = await fetch(`${resolveBaseUrl()}/api/v1/creatives/compose`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      return { data: null, error: await extractErrorDetail(res, "Unable to compose creatives right now.") };
    }
    const data = (await res.json()) as ComposeResponse;
    return { data, error: null };
  } catch {
    return {
      data: null,
      error: "Could not reach the TRENDORA backend API. Start the backend server or configure NEXT_PUBLIC_API_BASE_URL.",
    };
  }
}

export async function exportCreativeDocument(
  payload: ExportRequest
): Promise<{ data: ExportResponse | null; error: string | null }> {
  try {
    const res = await fetch(`${resolveBaseUrl()}/api/v1/creatives/export`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      return {
        data: null,
        error: await extractErrorDetail(res, "Unable to render export right now."),
      };
    }
    const data = (await res.json()) as ExportResponse;
    return { data, error: null };
  } catch {
    return {
      data: null,
      error: "Could not reach the TRENDORA export worker. Ensure the backend API is running.",
    };
  }
}
