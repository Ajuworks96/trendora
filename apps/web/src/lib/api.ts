import type {
  CapabilitiesResponse,
  FontsResponse,
  FormatsResponse,
  HealthResponse,
  IntelligenceAnalyzeRequest,
  IntelligenceAnalyzeResponse,
} from "@/types/system";

function resolveBaseUrl(): string {
  if (typeof window === "undefined") {
    return process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";
  }
  return process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";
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
      const errBody = (await res.json().catch(() => null)) as
        | { detail?: { message?: string } | string }
        | null;
      const msg =
        typeof errBody?.detail === "string"
          ? errBody.detail
          : errBody?.detail?.message || "Unable to analyze prompt right now.";
      return { data: null, error: msg };
    }
    const data = (await res.json()) as IntelligenceAnalyzeResponse;
    return { data, error: null };
  } catch {
    return { data: null, error: "Could not reach the creative intelligence API." };
  }
}
