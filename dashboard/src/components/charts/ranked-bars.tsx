"use client";

import { useState } from "react";
import { brandColor, fmtInt, fmtPct } from "@/lib/format";

export type RankedRow = { id: string; name: string; value: number; share: number; focus?: boolean };

export function RankedBars({ rows, unit = "mentions" }: { rows: RankedRow[]; unit?: string }) {
  const [hover, setHover] = useState<string | null>(null);
  const max = Math.max(...rows.map((r) => r.share), 1);
  const sorted = [...rows].sort((a, b) => b.value - a.value);

  return (
    <ol className="flex flex-col gap-3" aria-label={`Share of ${unit} by organization`}>
      {sorted.map((r, i) => {
        const dim = hover && hover !== r.id;
        return (
          <li
            key={r.name}
            className="grid grid-cols-[minmax(0,150px)_1fr] items-center gap-4 sm:grid-cols-[minmax(0,190px)_1fr]"
            onPointerEnter={() => setHover(r.id)}
            onPointerLeave={() => setHover(null)}
          >
            <span
              className={`truncate text-[14px] transition-opacity duration-150 ${
                r.focus ? "font-medium text-ink" : "text-ink-2"
              } ${dim ? "opacity-50" : ""}`}
            >
              {r.name}
            </span>
            <span className="relative flex h-6 items-center" title={`${r.name}: ${fmtInt(r.value)} ${unit}, ${fmtPct(r.share)}`}>
              <span
                className="h-full rounded-r-[4px] transition-opacity duration-150"
                style={{
                  width: `max(${(r.share / max) * 82}%, 3px)`,
                  background: brandColor(r.id),
                  opacity: dim ? 0.35 : 1,
                }}
              />
              <span className="tnum ml-2.5 whitespace-nowrap text-[13px] text-ink">
                <span className="font-medium">{fmtPct(r.share)}</span>
                <span className="text-ink-3"> · {fmtInt(r.value)}</span>
              </span>
            </span>
          </li>
        );
      })}
    </ol>
  );
}
