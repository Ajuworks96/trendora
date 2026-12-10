import { Suspense } from "react";
import { ResultsWorkspace } from "@/components/ResultsWorkspace";
import { FALLBACK_FORMATS } from "@/data/fallbackFormats";
import { getFormats } from "@/lib/api";

interface CreationsPageProps {
  searchParams: Promise<{ view?: string }>;
}

export default async function CreationsPage({ searchParams }: CreationsPageProps) {
  const [formatsRes, params] = await Promise.all([getFormats(), searchParams]);
  const formats = formatsRes?.formats?.length ? formatsRes.formats : FALLBACK_FORMATS;

  return (
    <Suspense fallback={<div className="mx-auto max-w-[1320px] px-4 py-12">Loading studio...</div>}>
      <ResultsWorkspace formats={formats} showWorkspaceFirst={params.view === "workspace"} />
    </Suspense>
  );
}
