import type { LegacyPeriod } from "./types";

export function legacyStats(p: LegacyPeriod, view = "quarter") {
  const value = (r: LegacyPeriod["rows"][number]) => (view === "quarter" ? r.quarter : (r.months[view] ?? 0));
  const rows = p.rows.map((r) => ({ ...r, value: value(r) })).sort((a, b) => b.value - a.value);
  const total = rows.reduce((a, r) => a + r.value, 0);
  const withShare = rows.map((r) => ({ ...r, share: (100 * r.value) / total }));
  const rmhc = withShare.find((r) => r.id === "rmhc")!;
  return { rows: withShare, total, rmhcShare: rmhc.share, rank: withShare.indexOf(rmhc) + 1, leader: withShare[0] };
}
