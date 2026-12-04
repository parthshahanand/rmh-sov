import Link from "next/link";
import { fmtPct } from "@/lib/format";

export type QuarterColumn = {
  id: string;
  label: string;
  value: number | null;
  rank: number | null;
  of: number;
  legacy: boolean;
  note?: string;
};

export function QuarterColumns({ cols, max = 30 }: { cols: QuarterColumn[]; max?: number }) {
  const breakAt = cols.findIndex((c) => !c.legacy && c.value !== null);
  return (
    <div>
      <div className="relative grid h-[240px] grid-flow-col auto-cols-fr items-end gap-3 border-b border-line sm:gap-6">
        {[0, 10, 20, 30].map((t) => (
          <div
            key={t}
            aria-hidden="true"
            className="pointer-events-none absolute inset-x-0 border-t border-[var(--grid)]"
            style={{ bottom: `${(t / max) * 100}%` }}
          >
            <span className="tnum absolute -top-2.5 left-0 -translate-x-full pr-2 text-[11px] text-ink-3">{t}%</span>
          </div>
        ))}
        {cols.map((c, i) => {
          const h = c.value === null ? 0 : (c.value / max) * 100;
          const inner = (
            <>
              {c.value === null ? (
                <span className="mb-2 text-center text-[12px] leading-snug text-ink-3">{c.note ?? "Not measured"}</span>
              ) : (
                <>
                  <span className="tnum mb-1.5 text-[13px] font-medium text-ink">{fmtPct(c.value)}</span>
                  <span
                    className="w-full max-w-[56px] rounded-t-[4px]"
                    style={{
                      height: `${h}%`,
                      background: c.legacy
                        ? "color-mix(in oklch, var(--s-rmhc) 28%, var(--surface))"
                        : "var(--s-rmhc)",
                    }}
                  />
                </>
              )}
            </>
          );
          return (
            <div key={c.id} className="relative z-[1] flex h-full flex-col items-center justify-end">
              {i === breakAt && breakAt > 0 && (
                <span aria-hidden="true" className="absolute -left-[7px] top-0 h-full border-l border-dashed border-line-strong sm:-left-[13px]" />
              )}
              {c.value === null ? (
                inner
              ) : (
                <Link
                  href={`/q/${c.id}`}
                  className="press flex h-full w-full flex-col items-center justify-end rounded-md hover:bg-[var(--surface-2)]"
                  aria-label={`${c.label}: RMHC ${fmtPct(c.value)} share of voice${c.legacy ? ", earlier estimate" : ""}. Open report.`}
                >
                  {inner}
                </Link>
              )}
            </div>
          );
        })}
      </div>
      <div className="grid grid-flow-col auto-cols-fr gap-3 pt-2.5 sm:gap-6">
        {cols.map((c) => (
          <div key={c.id} className="text-center">
            <div className="text-[13px] font-medium text-ink">{c.label}</div>
            <div className="text-[12px] text-ink-3">
              {c.value === null ? "No report" : c.legacy ? `Estimate · rank ${c.rank} of ${c.of}` : `Counted · rank ${c.rank} of ${c.of}`}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
