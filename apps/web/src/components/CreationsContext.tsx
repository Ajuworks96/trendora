"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import type { CuratedCreativeItem } from "@/data/curatedCreatives";
import type {
  ComposeResponse,
  IntelligenceAnalyzeResponse,
  ReferenceAnalysisResult,
} from "@/types/system";

export interface StudioDraft {
  prompt: string;
  formatKey: string;
  styleId: string | null;
  styleName: string | null;
  photoPreviewUrl: string | null;
  photoName: string | null;
  photoAssetId: string | null;
  photoLowResWarning: boolean;
  referencePreviewUrl: string | null;
  referenceName: string | null;
  referenceAssetId: string | null;
  referenceAnalysis: ReferenceAnalysisResult | null;
  editedHeadline: string;
}

interface CreationsContextValue {
  draft: StudioDraft;
  setPrompt: (prompt: string) => void;
  setFormatKey: (formatKey: string) => void;
  setSelectedStyle: (styleId: string | null, styleName: string | null) => void;
  setPhoto: (
    previewUrl: string | null,
    name: string | null,
    assetId?: string | null,
    lowResWarning?: boolean
  ) => void;
  setReference: (
    previewUrl: string | null,
    name: string | null,
    assetId?: string | null,
    analysis?: ReferenceAnalysisResult | null
  ) => void;
  setEditedHeadline: (headline: string) => void;
  applyComposerPreset: (opts: {
    prompt: string;
    formatKey?: string;
    styleId?: string | null;
    styleName?: string | null;
  }) => void;
  recentPrompts: string[];
  recordPromptRun: (prompt: string) => void;
  savedIds: string[];
  toggleSaved: (id: string) => void;
  isSaved: (id: string) => boolean;
  lightboxItem: CuratedCreativeItem | null;
  openLightbox: (item: CuratedCreativeItem) => void;
  closeLightbox: () => void;
  intelligenceResult: IntelligenceAnalyzeResponse | null;
  setIntelligenceResult: (res: IntelligenceAnalyzeResponse | null) => void;
  composeResult: ComposeResponse | null;
  setComposeResult: (res: ComposeResponse | null) => void;
}

const DEFAULT_DRAFT: StudioDraft = {
  prompt: "",
  formatKey: "auto",
  styleId: null,
  styleName: null,
  photoPreviewUrl: null,
  photoName: null,
  photoAssetId: null,
  photoLowResWarning: false,
  referencePreviewUrl: null,
  referenceName: null,
  referenceAssetId: null,
  referenceAnalysis: null,
  editedHeadline: "",
};

const SAVED_STORAGE_KEY = "trendora_saved_creatives_v1";
const PROMPTS_STORAGE_KEY = "trendora_recent_prompts_v1";
const DRAFT_STORAGE_KEY = "trendora_studio_draft_v1";
const COMPOSE_STORAGE_KEY = "trendora_compose_result_v1";

const CreationsContext = createContext<CreationsContextValue | null>(null);

export function CreationsProvider({ children }: { children: React.ReactNode }) {
  const [draft, setDraft] = useState<StudioDraft>(DEFAULT_DRAFT);
  const [recentPrompts, setRecentPrompts] = useState<string[]>([]);
  const [savedIds, setSavedIds] = useState<string[]>([]);
  const [lightboxItem, setLightboxItem] = useState<CuratedCreativeItem | null>(null);
  const [intelligenceResult, setIntelligenceResultState] =
    useState<IntelligenceAnalyzeResponse | null>(null);
  const [composeResult, setComposeResultState] = useState<ComposeResponse | null>(null);

  const setIntelligenceResult = useCallback((res: IntelligenceAnalyzeResponse | null) => {
    setIntelligenceResultState(res);
    try {
      if (res) {
        window.sessionStorage.setItem("trendora_intelligence_v1", JSON.stringify(res));
      } else {
        window.sessionStorage.removeItem("trendora_intelligence_v1");
      }
    } catch {
      // Ignore quota errors
    }
  }, []);

  const setComposeResult = useCallback(
    (res: ComposeResponse | null) => {
      setComposeResultState(res);
      if (res) {
        setIntelligenceResult({
          brief: res.brief,
          variations: res.variations,
          requested_provider: res.requested_provider,
          active_provider: res.active_provider,
        });
      }
      try {
        if (res) {
          window.sessionStorage.setItem(COMPOSE_STORAGE_KEY, JSON.stringify(res));
        } else {
          window.sessionStorage.removeItem(COMPOSE_STORAGE_KEY);
        }
      } catch {
        // Ignore quota errors
      }
    },
    [setIntelligenceResult]
  );

  useEffect(() => {
    try {
      const savedRaw = window.localStorage.getItem(SAVED_STORAGE_KEY);
      if (savedRaw) {
        const parsed = JSON.parse(savedRaw) as unknown;
        if (Array.isArray(parsed)) {
          setSavedIds(parsed.filter((item): item is string => typeof item === "string"));
        }
      }
      const promptsRaw = window.localStorage.getItem(PROMPTS_STORAGE_KEY);
      if (promptsRaw) {
        const parsed = JSON.parse(promptsRaw) as unknown;
        if (Array.isArray(parsed)) {
          setRecentPrompts(parsed.filter((item): item is string => typeof item === "string").slice(0, 5));
        }
      }
      const draftRaw = window.sessionStorage.getItem(DRAFT_STORAGE_KEY);
      if (draftRaw) {
        const parsed = JSON.parse(draftRaw) as Partial<StudioDraft>;
        setDraft((prev) => ({
          ...prev,
          prompt: typeof parsed.prompt === "string" ? parsed.prompt : prev.prompt,
          formatKey: typeof parsed.formatKey === "string" ? parsed.formatKey : prev.formatKey,
          styleId: typeof parsed.styleId === "string" ? parsed.styleId : null,
          styleName: typeof parsed.styleName === "string" ? parsed.styleName : null,
          photoAssetId: typeof parsed.photoAssetId === "string" ? parsed.photoAssetId : null,
          photoName: typeof parsed.photoName === "string" ? parsed.photoName : null,
          referenceAssetId: typeof parsed.referenceAssetId === "string" ? parsed.referenceAssetId : null,
          referenceName: typeof parsed.referenceName === "string" ? parsed.referenceName : null,
          editedHeadline: typeof parsed.editedHeadline === "string" ? parsed.editedHeadline : "",
        }));
      }
      const composeRaw = window.sessionStorage.getItem(COMPOSE_STORAGE_KEY);
      if (composeRaw) {
        setComposeResultState(JSON.parse(composeRaw) as ComposeResponse);
      }
      const intelRaw = window.sessionStorage.getItem("trendora_intelligence_v1");
      if (intelRaw) {
        setIntelligenceResultState(JSON.parse(intelRaw) as IntelligenceAnalyzeResponse);
      }
    } catch {
      // Ignore storage read errors
    }
  }, []);

  const persistDraftTextFields = useCallback((next: StudioDraft) => {
    try {
      window.sessionStorage.setItem(
        DRAFT_STORAGE_KEY,
        JSON.stringify({
          prompt: next.prompt,
          formatKey: next.formatKey,
          styleId: next.styleId,
          styleName: next.styleName,
          photoAssetId: next.photoAssetId,
          photoName: next.photoName,
          referenceAssetId: next.referenceAssetId,
          referenceName: next.referenceName,
          editedHeadline: next.editedHeadline,
        })
      );
    } catch {
      // Ignore storage quota errors
    }
  }, []);

  const setPrompt = useCallback(
    (prompt: string) => {
      setDraft((prev) => {
        const next = { ...prev, prompt };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const setFormatKey = useCallback(
    (formatKey: string) => {
      setDraft((prev) => {
        const next = { ...prev, formatKey };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const setSelectedStyle = useCallback(
    (styleId: string | null, styleName: string | null) => {
      setDraft((prev) => {
        const next = { ...prev, styleId, styleName };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const setPhoto = useCallback(
    (
      photoPreviewUrl: string | null,
      photoName: string | null,
      photoAssetId: string | null = null,
      photoLowResWarning = false
    ) => {
      setDraft((prev) => {
        const next: StudioDraft = {
          ...prev,
          photoPreviewUrl,
          photoName,
          photoAssetId,
          photoLowResWarning,
        };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const setReference = useCallback(
    (
      referencePreviewUrl: string | null,
      referenceName: string | null,
      referenceAssetId: string | null = null,
      referenceAnalysis: ReferenceAnalysisResult | null = null
    ) => {
      setDraft((prev) => {
        const next: StudioDraft = {
          ...prev,
          referencePreviewUrl,
          referenceName,
          referenceAssetId,
          referenceAnalysis,
        };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const setEditedHeadline = useCallback(
    (editedHeadline: string) => {
      setDraft((prev) => {
        const next = { ...prev, editedHeadline };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const applyComposerPreset = useCallback(
    (opts: {
      prompt: string;
      formatKey?: string;
      styleId?: string | null;
      styleName?: string | null;
    }) => {
      setDraft((prev) => {
        const next: StudioDraft = {
          ...prev,
          prompt: opts.prompt,
          formatKey: opts.formatKey ?? prev.formatKey,
          styleId: opts.styleId === undefined ? prev.styleId : opts.styleId,
          styleName: opts.styleName === undefined ? prev.styleName : opts.styleName,
        };
        persistDraftTextFields(next);
        return next;
      });
    },
    [persistDraftTextFields]
  );

  const recordPromptRun = useCallback((prompt: string) => {
    const clean = prompt.trim();
    if (!clean) return;
    setRecentPrompts((prev) => {
      const updated = [clean, ...prev.filter((item) => item !== clean)].slice(0, 5);
      try {
        window.localStorage.setItem(PROMPTS_STORAGE_KEY, JSON.stringify(updated));
      } catch {
        // Ignore storage write errors
      }
      return updated;
    });
  }, []);

  const toggleSaved = useCallback((id: string) => {
    setSavedIds((prev) => {
      const next = prev.includes(id) ? prev.filter((item) => item !== id) : [id, ...prev];
      try {
        window.localStorage.setItem(SAVED_STORAGE_KEY, JSON.stringify(next));
      } catch {
        // Ignore storage write errors
      }
      return next;
    });
  }, []);

  const isSaved = useCallback((id: string) => savedIds.includes(id), [savedIds]);
  const openLightbox = useCallback((item: CuratedCreativeItem) => setLightboxItem(item), []);
  const closeLightbox = useCallback(() => setLightboxItem(null), []);

  return (
    <CreationsContext.Provider
      value={{
        draft,
        setPrompt,
        setFormatKey,
        setSelectedStyle,
        setPhoto,
        setReference,
        setEditedHeadline,
        applyComposerPreset,
        recentPrompts,
        recordPromptRun,
        savedIds,
        toggleSaved,
        isSaved,
        lightboxItem,
        openLightbox,
        closeLightbox,
        intelligenceResult,
        setIntelligenceResult,
        composeResult,
        setComposeResult,
      }}
    >
      {children}
    </CreationsContext.Provider>
  );
}

export function useCreations(): CreationsContextValue {
  const ctx = useContext(CreationsContext);
  if (!ctx) {
    throw new Error("useCreations must be used within CreationsProvider");
  }
  return ctx;
}
