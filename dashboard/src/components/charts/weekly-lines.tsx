"use client";

import { useMemo, useRef, useState } from "react";
import type { Brand, BrandId } from "@/lib/types";
import { fmtInt, fmtShortDate } from "@/lib/format";

type Week = { week: string; counts: Record<BrandId, number> };

const W = 720;
const H = 240;
const PAD = { l: 36, r: 150, t: 12, b: 28 };

export function WeeklyLines({ weeks, brands, focus = "rmhc" }: { weeks: Week[]; brands: Brand[]; focus?: BrandId }) {
  const [active, setActive] = useState<number | null>(null);
  const [highlight, setHighlight] = useState<BrandId>(focus);
  const svgRef = useRef<SVGSVGElement>(null);

  const { max, x, y } = useMemo(() => {
    const max = Math.max(5, ...weeks.flatMap((w) => brands.map((b) => w.counts[b.id] ?? 0)));
    const nice = Math.ceil(max / 10) * 10;
    const x = (i: number) => PAD.l + (i * (W - PAD.l - PAD.r)) / Math.max(1, weeks.length - 1);
    const y = (v: number) => PAD.t + (1 - v / nice) * (H - PAD.t - PAD.b);
    return { max: nice, x, y };
  }, [weeks, brands]);

  const path = (id: BrandId) => weeks.map((w, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(w.counts[id] ?? 0).toFixed(1)}`).join("");

  const onMove = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = svgRef.current!.getBoundingClientRect();
    const px = ((e.clientX - r.left) / r.width) * W;
    const i = Math.round(((px - PAD.l) / (W - PAD.l - PAD.r)) * (weeks.length - 1));
    setActive(Math.max(0, Math.min(weeks.length - 1, i)));
  };

  const ordered = [...brands.filter((b) => b.id !== highlight), brands.find((b) => b.id === highlight)!];
  const last = weeks.length - 1;
  const endLabels = [highlight];

  return (
    <div className="relative">
      <div className="mb-3 flex flex-wrap gap-x-4 gap-y-2" role="group" aria-label="Highlight an organization">
        {brands.map((b) => (
          <button
            key={b.id}
            type="button"
            aria-pressed={highlight === b.id}
            onClick={() => setHighlight(b.id)}
            className={`press touch-target flex items-center gap-1.5 rounded-md px-1.5 py-0.5 text-[12px] ${
              highlight === b.id ? "bg-surface-2 font-medium text-ink" : "text-ink-3 hover:text-ink"
            }`}
          >
            <span aria-hidden="true" className="h-[2px] w-3 rounded-full" style={{ background: `var(--s-${b.id})` }} />
            {b.short}
          </button>
        ))}
      </div>
      <svg
        ref={svgRef}
        viewBox={`0 0 ${W} ${H}`}
        className="w-full touch-none select-none"
        role="img"
        aria-label={`Weekly mentions per organization. Highlighted: ${brands.find((b) => b.id === highlight)?.name}.`}
        onPointerMove={onMove}
        onPointerLeave={() => setActive(null)}
      >
        {[0, 0.5, 1].map((t) => (
          <g key={t}>
            <line x1={PAD.l} x2={W - PAD.r} y1={y(max * t)} y2={y(max * t)} stroke="var(--grid)" strokeWidth={1} />
            <text x={PAD.l - 8} y={y(max * t) + 4} textAnchor="end" className="tnum fill-[var(--ink-3)] text-[11px]">
              {fmtInt(max * t)}
            </text>
          </g>
        ))}
        {weeks.map((w, i) =>
          i % Math.ceil(weeks.length / 6) === 0 ? (
            <text key={w.week} x={x(i)} y={H - 8} textAnchor="middle" className="fill-[var(--ink-3)] text-[11px]">
              {fmtShortDate(w.week)}
            </text>
          ) : null,
        )}
        {ordered.map((b) => {
          const on = b.id === highlight;
          return (
            <path
              key={b.id}
              d={path(b.id)}
              fill="none"
              stroke={on ? `var(--s-${b.id})` : "var(--s-other)"}
              strokeWidth={on ? 2.25 : 1.25}
              strokeLinejoin="round"
              strokeLinecap="round"
              
            />
          );
        })}
        {endLabels.map((id) => {
          const b = brands.find((x) => x.id === id)!;
          return (
            <g key={id}>
              <circle cx={x(last)} cy={y(weeks[last].counts[id] ?? 0)} r={4} fill={`var(--s-${id})`} stroke="var(--surface)" strokeWidth={2} />
              <text x={x(last) + 9} y={y(weeks[last].counts[id] ?? 0) + 4} className="fill-[var(--ink)] text-[12px] font-medium">
                {b.short}
              </text>
            </g>
          );
        })}
        {active !== null && (
          <line x1={x(active)} x2={x(active)} y1={PAD.t} y2={H - PAD.b} stroke="var(--line-strong)" strokeWidth={1} />
        )}
      </svg>
      {active !== null && (
        <div
          className="pointer-events-none absolute top-10 z-10 min-w-[180px] rounded-lg border border-transparent bg-surface p-2.5 text-[12px] shadow-[0_0_0_1px_rgb(var(--ink-rgb)/0.08),0_4px_8px_-4px_rgb(var(--ink-rgb)/0.16),0_1px_2px_rgb(var(--ink-rgb)/0.12)]"
          style={{
            left: `${(x(active) / W) * 100}%`,
            transform: x(active) > W * 0.6 ? "translateX(calc(-100% - 12px))" : "translateX(12px)",
          }}
        >
          <div className="mb-1.5 font-medium text-ink">Week of {fmtShortDate(weeks[active].week)}</div>
          {[...brands]
            .sort((a, b) => (weeks[active].counts[b.id] ?? 0) - (weeks[active].counts[a.id] ?? 0))
            .map((b) => (
              <div key={b.id} className="flex items-center justify-between gap-4 py-[1px]">
                <span className={`flex items-center gap-1.5 ${b.id === highlight ? "font-medium text-ink" : "text-ink-2"}`}>
                  <span aria-hidden="true" className="size-2 rounded-full" style={{ background: `var(--s-${b.id})` }} />
                  {b.short}
                </span>
                <span className="tnum text-ink">{fmtInt(weeks[active].counts[b.id] ?? 0)}</span>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}
