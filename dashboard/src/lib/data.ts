import raw from "@/data/sov.json";
import type { BrandId, Dataset, LegacyPeriod, MeasuredPeriod, Period } from "./types";
import { shares } from "./format";

export const dataset = raw as unknown as Dataset;

export const brands = dataset.brands;

export const getPeriod = (id: string): Period | undefined => dataset.periods.find((p) => p.id === id);

export const measuredPeriods = () => dataset.periods.filter((p): p is MeasuredPeriod => p.kind === "measured");
export const legacyPeriods = () => dataset.periods.filter((p): p is LegacyPeriod => p.kind === "legacy");

export function periodStats(p: MeasuredPeriod) {
  const { total, pct } = shares(p.totals);
  const ranked = (Object.keys(p.totals) as BrandId[]).sort((a, b) => p.totals[b] - p.totals[a]);
  const eng = shares(p.engagement);
  const leader = ranked[0];
  return {
    total,
    pct,
    ranked,
    rank: ranked.indexOf("rmhc") + 1,
    leader,
    rmhcShare: pct.rmhc,
    newsShare: p.byChannel.news ? shares(p.byChannel.news).pct.rmhc : 0,
    newsRank: rankText(p.byChannel.news ?? ({} as Record<BrandId, number>)),
    rmhcCount: p.totals.rmhc,
    engagementShare: eng.pct.rmhc,
    engagementRank: (Object.keys(p.engagement) as BrandId[]).sort((a, b) => p.engagement[b] - p.engagement[a]).indexOf("rmhc") + 1,
  };
}

export { legacyStats } from "./data-client";

function rankText(counts: Record<BrandId, number>) {
  const mine = counts.rmhc ?? 0;
  const above = Object.values(counts).filter((v) => v > mine).length;
  const tied = Object.values(counts).filter((v) => v === mine).length > 1;
  return `${tied ? "Tied for " : "Rank "}${above + 1}`;
}
