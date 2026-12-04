import Link from "next/link";
import { brands, legacyPeriods, legacyStats, measuredPeriods, periodStats } from "@/lib/data";
import { fmtPct } from "@/lib/format";
import { Note, PageHeader, Section, StatTile } from "@/components/ui";
import { QuarterColumns, type QuarterColumn } from "@/components/charts/quarter-columns";

const Q2_2026: QuarterColumn = { id: "2026-Q2", label: "Q2 2026", value: null, rank: null, of: 7, legacy: false, note: "Not measured" };

export default function Overview() {
  const measured = measuredPeriods();
  const legacy = legacyPeriods();
  const latest = measured[measured.length - 1];
  const prev = measured[measured.length - 2];
  const ls = periodStats(latest);
  const ps = prev ? periodStats(prev) : null;

  const cols: QuarterColumn[] = [
    ...legacy.map((p) => {
      const ls = legacyStats(p);
      return { id: p.id, label: p.short, value: ls.rmhcShare, rank: ls.rank, of: 9, legacy: true };
    }),
    { ...Q2_2026, label: "Q2 2026" },
    ...measured.map((p) => {
      const s = periodStats(p);
      return { id: p.id, label: p.short, value: s.rmhcShare, rank: s.rank, of: 7, legacy: false };
    }),
  ];

  const delta = ps ? ls.rmhcShare - ps.rmhcShare : null;

  return (
    <div className="flex flex-col gap-5">
      <PageHeader title="RMHC share of voice" meta="Ronald McDonald House Canada compared with six Canadian charities, every quarter we have reported." />

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <StatTile
          hero
          label={`RMHC share of voice, ${latest.label}`}
          value={fmtPct(ls.rmhcShare)}
          sub={latest.partial ? "Quarter in progress" : undefined}
        />
        <StatTile label="Rank among 7 organizations" value={`${ls.rank} of 7`} sub={`${brands.find((b) => b.id === ls.leader)!.short} ranks first`} />
        {ps && delta !== null && (
          <StatTile
            label={`Change since ${prev.label}`}
            value={`${delta >= 0 ? "+" : "−"}${Math.abs(delta).toFixed(1)} pts`}
            sub={`${fmtPct(ps.rmhcShare)} in ${prev.label}`}
          />
        )}
      </div>

      <Section
        title="RMHC share of voice by quarter"
        lede="Select a column to open that quarter. Pale columns are earlier estimates that compared 9 organizations, so they don't line up exactly with the counted quarters to the right of the dashed line."
      >
        <div className="pl-8">
          <QuarterColumns cols={cols} />
        </div>
      </Section>

      <Section title="Share of voice for every organization" lede="Counted quarters only, so each column compares the same 7 organizations.">
        <div className="-mx-1 overflow-x-auto px-1">
          <table className="w-full min-w-[520px] text-[14px]">
            <thead>
              <tr className="border-b border-line text-left text-[13px] text-ink-3">
                <th scope="col" className="pb-2.5 font-medium">
                  Organization
                </th>
                {measured.map((p) => (
                  <th key={p.id} scope="col" className="pb-2.5 text-right font-medium">
                    <Link href={`/q/${p.id}`} className="hover:text-ink">
                      {p.label}
                    </Link>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {[...brands]
                .sort((a, b) => ls.pct[b.id] - ls.pct[a.id])
                .map((b) => (
                  <tr key={b.id} className="border-b border-line last:border-0">
                    <th scope="row" className={`py-2.5 text-left font-normal ${b.focus ? "font-medium text-ink" : "text-ink-2"}`}>
                      <span className="flex items-center gap-2">
                        <span aria-hidden="true" className="size-2 rounded-full" style={{ background: `var(--s-${b.id})` }} />
                        {b.name}
                      </span>
                    </th>
                    {measured.map((p) => (
                      <td key={p.id} className={`tnum py-2.5 text-right ${b.focus ? "font-medium text-ink" : "text-ink-2"}`}>
                        {fmtPct(periodStats(p).pct[b.id])}
                      </td>
                    ))}
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Note>
        <p>
          From {measured[0].label}, every number comes from mentions we found, dated, and checked one by one, and each quarter page
          lists them. SickKids counts the foundation only. Earlier quarters used AI estimates of 9 organizations.
        </p>
      </Note>
    </div>
  );
}
