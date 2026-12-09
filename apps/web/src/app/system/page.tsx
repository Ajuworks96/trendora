import { Server, CheckCircle2, AlertCircle, Clock } from "lucide-react";
import { getCapabilities, getFonts, getHealth } from "@/lib/api";

export default async function SystemPage() {
  const [health, capabilities, fonts] = await Promise.all([
    getHealth(),
    getCapabilities(),
    getFonts(),
  ]);

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-14">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="inline-flex items-center gap-1.5 font-grotesk text-xs font-semibold tracking-[0.14em] text-[#a64329] uppercase">
            <Server className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Runtime Diagnostics &amp; Truthful Capability Probe</span>
          </p>
          <h1 className="font-editorial mt-2 text-3xl font-semibold text-[#141311]">
            System Foundation Status
          </h1>
        </div>

        <span
          className={`inline-flex items-center gap-2 border px-3 py-1.5 text-xs font-semibold uppercase ${
            health?.status === "ok"
              ? "border-[#24573e] bg-white text-[#24573e]"
              : "border-[#a64329] bg-white text-[#a64329]"
          }`}
        >
          {health?.status === "ok" ? (
            <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
          ) : (
            <AlertCircle className="h-3.5 w-3.5" aria-hidden="true" />
          )}
          <span>{health ? `API ${health.status}` : "API Unreachable"}</span>
        </span>
      </div>

      {/* Health & Resource Limits */}
      <div className="mt-8 grid gap-4 md:grid-cols-3">
        <div className="border border-[#dbd5c9] bg-white p-5">
          <p className="text-xs font-semibold tracking-[0.08em] text-[#5a564e] uppercase">
            Database &amp; Storage
          </p>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">PostgreSQL</dt>
              <dd className="font-medium">
                {health?.db_ok ? `Connected (${health.db_latency_ms} ms)` : "Unavailable"}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Local Storage</dt>
              <dd className="font-medium">{health?.storage_writable ? "Writable" : "Unavailable"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Bundled Fonts</dt>
              <dd className="font-medium">
                {health
                  ? `${health.fonts_verified_count}/${health.fonts_expected_count} SIL OFL 1.1`
                  : "Unknown"}
              </dd>
            </div>
          </dl>
        </div>

        <div className="border border-[#dbd5c9] bg-white p-5">
          <p className="text-xs font-semibold tracking-[0.08em] text-[#5a564e] uppercase">
            Active AI Modes
          </p>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">LLM Provider</dt>
              <dd className="font-medium">{capabilities?.llm_active_mode ?? "unavailable"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Vision Provider</dt>
              <dd className="font-medium">{capabilities?.vision_mode ?? "unavailable"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Image Generation</dt>
              <dd className="font-medium">{capabilities?.image_generation_mode ?? "disabled"}</dd>
            </div>
          </dl>
        </div>

        <div className="border border-[#dbd5c9] bg-white p-5">
          <p className="text-xs font-semibold tracking-[0.08em] text-[#5a564e] uppercase">
            Configurable VPS Limits
          </p>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Profile</dt>
              <dd className="font-medium">{capabilities?.vps_profile ?? "tier_lite"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Render Concurrency</dt>
              <dd className="font-medium">
                {capabilities?.resource_limits?.max_render_concurrency ?? 1}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-[#5a564e]">Max Upload</dt>
              <dd className="font-medium">{capabilities?.max_upload_mb ?? 15} MB</dd>
            </div>
          </dl>
        </div>
      </div>

      {/* Engine Schedule Transparency */}
      <section className="mt-10 border border-[#dbd5c9] bg-white p-6">
        <h2 className="font-editorial text-xl font-medium text-[#141311]">
          Modular Engine Readiness (Milestone 01 Baseline)
        </h2>
        <div className="mt-4 divide-y divide-[#ede8dd]">
          {(capabilities?.engines ?? []).map((engine) => (
            <div key={engine.id} className="flex items-center justify-between py-3 text-sm">
              <div>
                <span className="font-medium text-[#141311]">{engine.name}</span>
                <span className="ml-2 text-xs text-[#5a564e]">({engine.milestone})</span>
              </div>
              <span className="inline-flex items-center gap-1.5 text-xs font-medium text-[#5a564e]">
                <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                <span>{engine.status}</span>
              </span>
            </div>
          ))}
        </div>
      </section>

      {/* Font Licensing Inventory */}
      <section className="mt-8 border border-[#dbd5c9] bg-white p-6">
        <h2 className="font-editorial text-xl font-medium text-[#141311]">
          Verified Font Assets ({fonts?.license_standard ?? "SIL OFL 1.1"})
        </h2>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          {(fonts?.families ?? []).map((fam) => (
            <div key={fam.slug} className="border border-[#ede8dd] p-3 text-xs">
              <p className="font-semibold text-[#141311]">{fam.family}</p>
              <p className="mt-1 text-[#5a564e]">
                Scripts: {fam.scripts.join(", ")} • {fam.license_verified ? "Verified" : "Pending"}
              </p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
