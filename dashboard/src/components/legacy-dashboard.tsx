"use client";

import { useState } from "react";
import { SegmentedControl, SegmentedControlIndicator, SegmentedControlItem } from "@ui-sdk/react/segmented-control";
import type { LegacyPeriod } from "@/lib/types";
import { legacyStats } from "@/lib/data-client";
import { fmtInt, fmtPct } from "@/lib/format";
import { Section, StatTile } from "@/components/ui";
import { RankedBars } from "@/components/charts/ranked-bars";

const SENT = [
  { key: "pos", label: "Positive", color: "var(--tone-pos)" },
  { key: "neu", label: "Neutral", color: "var(--tone-neu)" },
  { key: "neg", label: "Negative", color: "var(--tone-neg)" },
] as const;

function TrendLines({ trend }: { trend: LegacyPeriod["trend"] }) {
  const [active, setActive] = useState<number | null>(null);
  const W = 720;
  const H = 260;
  const P = { l: 52, r: 16, t: 14, b: 30 };
  const max = Math.ceil(Math.max(...trend.series.flatMap((s) => s.values)) / 1000) * 1000;
  const n = trend.labels.length;
  const x = (i: number) => P.l + (n === 1 ? 0 : (i * (W - P.l - P.r)) / (n - 1));
  const y = (v: number) => P.t + (1 - v / max) * (H - P.t - P.b);
  const ordered = [...trend.series.filter((s) => s.id !== "rmhc"), ...trend.series.filter((s) => s.id === "rmhc")];

  return (
    <div className="relative">
      <div className="mb-3 flex flex-wrap gap-x-4 gap-y-1.5">
        {trend.series.map((s) => (
          <span key={s.id} className={`flex items-center gap-1.5 text-[12px] ${s.id === "rmhc" ? "font-medium text-ink" : "text-ink-2"}`}>
            <span aria-hidden="true" className="h-[2px] w-3 rounded-full" style={{ background: `var(--s-${s.id})` }} />
            {s.name}
          </span>
        ))}
      </div>
      <svg
        viewBox={`0 0 ${W} ${H}`}
        className="w-full touch-none select-none"
        role="img"
        aria-label={`Mentions by ${trend.unit} for ${trend.series.map((s) => s.name).join(", ")}`}
        onPointerMove={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          const px = ((e.clientX - r.left) / r.width) * W;
          setActive(Math.max(0, Math.min(n - 1, Math.round(((px - P.l) / (W - P.l - P.r)) * (n - 1)))));
        }}
        onPointerLeave={() => setActive(null)}
      >
        {[0, 0.5, 1].map((t) => (
          <g key={t}>
            <line x1={P.l} x2={W - P.r} y1={y(max * t)} y2={y(max * t)} stroke="var(--grid)" />
            <text x={P.l - 8} y={y(max * t) + 4} textAnchor="end" className="tnum fill-[var(--ink-3)] text-[11px]">
              {fmtInt(max * t)}
            </text>
          </g>
        ))}
        {trend.labels.map((l, i) =>
          n <= 6 || i % 2 === 0 ? (
            <text key={l} x={x(i)} y={H - 8} textAnchor="middle" className="fill-[var(--ink-3)] text-[11px]">
              {l}
            </text>
          ) : null,
        )}
        {ordered.map((s) => (
          <path
            key={s.id}
            d={s.values.map((v, i) => `${i ? "L" : "M"}${x(i)},${y(v)}`).join("")}
            fill="none"
            stroke={`var(--s-${s.id})`}
            strokeWidth={s.id === "rmhc" ? 2.5 : 1.75}
            strokeLinejoin="round"
            strokeLinecap="round"
          />
        ))}
        {active !== null && <line x1={x(active)} x2={x(active)} y1={P.t} y2={H - P.b} stroke="var(--line-strong)" />}
      </svg>
      {active !== null && (
        <div
          className="pointer-events-none absolute top-12 z-10 min-w-[190px] rounded-lg border border-transparent bg-surface p-2.5 text-[12px] shadow-[0_0_0_1px_rgb(var(--ink-rgb)/0.08),0_4px_8px_-4px_rgb(var(--ink-rgb)/0.16),0_1px_2px_rgb(var(--ink-rgb)/0.12)]"
          style={{ left: `${(x(active) / W) * 100}%`, transform: x(active) > W * 0.6 ? "translateX(calc(-100% - 12px))" : "translateX(12px)" }}
        >
          <div className="mb-1.5 font-medium text-ink">{trend.labels[active]}</div>
          {[...trend.series]
            .sort((a, b) => b.values[active] - a.values[active])
            .map((s) => (
              <div key={s.id} className="flex justify-between gap-4 py-[1px]">
                <span className="flex items-center gap-1.5 text-ink-2">
                  <span aria-hidden="true" className="size-2 rounded-full" style={{ background: `var(--s-${s.id})` }} />
                  {s.name}
                </span>
                <span className="tnum text-ink">{fmtInt(s.values[active])}</span>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}

export function LegacyDashboard({ p }: { p: LegacyPeriod }) {
  const [view, setView] = useState("quarter");
  const s = legacyStats(p, view);
  const top5 = legacyStats(p).rows.slice(0, 5);
  const viewLabel = view === "quarter" ? p.label : `${view} ${p.end.slice(0, 4)}`;

  return (
    <div className="flex flex-col gap-5">
      <div className="-mx-1 overflow-x-auto px-1 pb-1">
        <SegmentedControl aria-label="Period" value={view} onValueChange={(v) => setView(v ?? "quarter")}>
          <SegmentedControlIndicator />
          <SegmentedControlItem value="quarter">Full quarter</SegmentedControlItem>
          {p.months.map((m) => (
            <SegmentedControlItem key={m} value={m}>
              {m}
            </SegmentedControlItem>
          ))}
        </SegmentedControl>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatTile hero label={`RMHC share of voice, ${viewLabel}`} value={fmtPct(s.rmhcShare)} sub={`Rank ${s.rank} of 9`} />
        <StatTile label="Total mentions, as reported" value={fmtInt(s.total)} sub={view === "quarter" ? p.totalChange : "Modelled by AI research tools"} />
        <StatTile label="Most mentioned" value={s.leader.name} sub={`${fmtPct(s.leader.share)} share of voice`} />
        <StatTile label="RMHC net sentiment" value={`+${p.netSentiment}`} sub={`Average for all 9: +${p.sectorSentiment}`} />
      </div>

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1.35fr_1fr]">
        <Section title="Share of voice by organization" lede="Grey bars are Food Banks Canada and Canadian Red Cross, which we no longer track.">
          <RankedBars key={view} rows={s.rows.map((r) => ({ id: r.id, name: r.name, value: r.value, share: r.share, focus: r.id === "rmhc" }))} />
        </Section>
        <Section title={view === "quarter" ? "Key points" : `${view} key points`}>
          <div className="prose-sov text-[14px]">
            {(p.insights[view] ?? []).map((t) => (
              <p key={t}>{t}</p>
            ))}
          </div>
          <div className="mt-5 rounded-[10px] p-4" style={{ background: "color-mix(in oklch, var(--s-rmhc) 9%, var(--surface))" }}>
            <p className="text-[14px] font-medium text-ink">{p.highlight.title}</p>
            <p className="mt-1 text-[13px] leading-relaxed text-ink-2">{p.highlight.body}</p>
          </div>
        </Section>
      </div>

      <Section title={`Mentions by ${p.trend.unit}`} lede={`The ${["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"][p.trend.series.length]} organizations the original dashboard tracked over time. Hover for each value.`}>
        <TrendLines trend={p.trend} />
      </Section>

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        <Section title="Tone of mentions" lede="Share of positive, neutral, and negative mentions for the five most mentioned organizations.">
          <div className="mb-3 flex gap-4 text-[12px] text-ink-2">
            {SENT.map((t) => (
              <span key={t.key} className="flex items-center gap-1.5">
                <span aria-hidden="true" className="size-2 rounded-sm" style={{ background: t.color }} />
                {t.label}
              </span>
            ))}
          </div>
          <ul className="flex flex-col gap-3">
            {top5.map((r) => (
              <li key={r.id} className="grid grid-cols-[140px_1fr] items-center gap-3">
                <span className={`truncate text-[14px] ${r.id === "rmhc" ? "font-medium text-ink" : "text-ink-2"}`}>{r.name}</span>
                <span className="flex h-6 gap-[2px] overflow-clip rounded-[4px]" title={`${r.name}: ${r.sentiment.pos}% positive, ${r.sentiment.neu}% neutral, ${r.sentiment.neg}% negative`}>
                  {SENT.map((t) => {
                    const v = r.sentiment[t.key];
                    return v > 0 ? (
                      <span
                        key={t.key}
                        className="tnum flex items-center pl-1.5 text-[11px] font-medium"
                        style={{ width: `${v}%`, background: t.color, color: t.key === "neu" ? "var(--on-fill-dark)" : "var(--on-fill-light)" }}
                      >
                        {v >= 12 ? `${v}%` : ""}
                      </span>
                    ) : null;
                  })}
                </span>
              </li>
            ))}
          </ul>
        </Section>

        <Section title="Where mentions happened" lede="RMHC's score on each channel compared with the average of all nine, as the original dashboard scored them.">
          <ul className="flex flex-col gap-3.5">
            {p.channels.labels.map((l, i) => (
              <li key={l} className="grid grid-cols-[140px_1fr] items-center gap-3">
                <span className="text-[14px] text-ink-2">{l}</span>
                <span className="flex flex-col gap-1">
                  <span className="flex items-center gap-2">
                    <span className="h-2.5 rounded-r-[3px]" style={{ width: `${p.channels.rmhc[i] * 0.8}%`, background: "var(--s-rmhc)" }} />
                    <span className="tnum text-[12px] text-ink">{p.channels.rmhc[i]}</span>
                  </span>
                  <span className="flex items-center gap-2">
                    <span className="h-2.5 rounded-r-[3px]" style={{ width: `${p.channels.avg[i] * 0.8}%`, background: "var(--s-foodbanks)" }} />
                    <span className="tnum text-[12px] text-ink-3">{p.channels.avg[i]}</span>
                  </span>
                </span>
              </li>
            ))}
          </ul>
          <div className="mt-4 flex gap-4 text-[12px] text-ink-2">
            <span className="flex items-center gap-1.5">
              <span aria-hidden="true" className="h-2.5 w-3 rounded-sm" style={{ background: "var(--s-rmhc)" }} />
              RMHC
            </span>
            <span className="flex items-center gap-1.5">
              <span aria-hidden="true" className="h-2.5 w-3 rounded-sm" style={{ background: "var(--s-foodbanks)" }} />
              Average of all 9
            </span>
          </div>
        </Section>
      </div>

      <Section title={`Every organization, ${viewLabel}`}>
        <div className="-mx-1 overflow-x-auto px-1">
          <table className="w-full min-w-[520px] text-[14px]">
            <thead>
              <tr className="border-b border-line text-left text-[13px] text-ink-3">
                <th scope="col" className="pb-2.5 font-medium">Organization</th>
                <th scope="col" className="pb-2.5 text-right font-medium">Mentions</th>
                <th scope="col" className="pb-2.5 text-right font-medium">Share of voice</th>
                <th scope="col" className="pb-2.5 text-right font-medium">Potential reach</th>
              </tr>
            </thead>
            <tbody>
              {s.rows.map((r) => (
                <tr key={r.id} className="border-b border-line last:border-0">
                  <th scope="row" className={`py-2.5 text-left font-normal ${r.id === "rmhc" ? "font-medium text-ink" : "text-ink-2"}`}>
                    <span className="flex items-center gap-2">
                      <span aria-hidden="true" className="size-2 rounded-full" style={{ background: `var(--s-${r.id})` }} />
                      {r.name}
                    </span>
                  </th>
                  <td className="tnum py-2.5 text-right text-ink-2">{fmtInt(r.value)}</td>
                  <td className={`tnum py-2.5 text-right ${r.id === "rmhc" ? "font-medium text-ink" : "text-ink-2"}`}>{fmtPct(r.share)}</td>
                  <td className="tnum py-2.5 text-right text-ink-3">{fmtInt(r.value * 142)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
    </div>
  );
}
