import Link from "next/link";
import { notFound } from "next/navigation";
import type { Metadata } from "next";
import { brands, dataset, getPeriod, periodStats } from "@/lib/data";
import type { LegacyPeriod, MeasuredPeriod } from "@/lib/types";
import { fmtDate, fmtInt, fmtPct } from "@/lib/format";
import { PageHeader, Section, StatTile } from "@/components/ui";
import { RankedBars } from "@/components/charts/ranked-bars";
import { WeeklyLines } from "@/components/charts/weekly-lines";
import { EventsTimeline } from "@/components/events-timeline";
import { MentionsExplorer } from "@/components/mentions-explorer";
import { LegacyDashboard } from "@/components/legacy-dashboard";

export const dynamicParams = false;

export function generateStaticParams() {
  return dataset.periods.map((p) => ({ id: p.id }));
}

export async function generateMetadata({ params }: PageProps<"/q/[id]">): Promise<Metadata> {
  const { id } = await params;
  const p = getPeriod(id);
  return { title: p ? `${p.label} share of voice | RMHC Canada` : "Not found" };
}

export default async function QuarterPage({ params }: PageProps<"/q/[id]">) {
  const { id } = await params;
  const p = getPeriod(id);
  if (!p) notFound();
  return p.kind === "measured" ? <Measured p={p} /> : <Legacy p={p} />;
}

function Measured({ p }: { p: MeasuredPeriod }) {
  const s = periodStats(p);
  const rows = brands.map((b) => ({ id: b.id, name: b.short, value: p.totals[b.id], share: s.pct[b.id], focus: b.focus }));
  const leaderName = brands.find((b) => b.id === s.leader)!.short;

  return (
    <div className="flex flex-col gap-5">
      <PageHeader
        title={`${p.label} share of voice`}
        meta={
          <>
            {fmtDate(p.start)} to {fmtDate(p.end)}
            {p.partial ? ", quarter in progress" : ""}. {fmtInt(s.total)} counted mentions of 7 organizations.
          </>
        }
      />

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <StatTile hero label="RMHC share of voice" value={fmtPct(s.rmhcShare)} sub={`Rank ${s.rank} of 7`} />
        <StatTile label="RMHC mentions counted" value={fmtInt(s.rmhcCount)} sub={`Out of ${fmtInt(s.total)} for all 7`} />
        <StatTile label="Leading organization" value={fmtPct(s.pct[s.leader])} sub={`${leaderName} ranks first`} />
      </div>

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1.35fr_1fr]">
        <Section title="Share of voice by organization" lede="Each organization's share of all counted mentions, with the mention count.">
          <RankedBars rows={rows} />
        </Section>
        <Section title={p.summary.headline}>
          <div className="prose-sov text-[14px]">
            {p.summary.body.map((t) => (
              <p key={t}>{t}</p>
            ))}
          </div>
        </Section>
      </div>

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1.35fr_1fr]">
        <div className="flex flex-col gap-5">
          <Section title="Mentions by week" lede="Pick an organization to highlight it. Hover the chart for each week's counts.">
            <WeeklyLines weeks={p.weekly} brands={brands} />
          </Section>
          <Section
            title="How much the result moves"
            lede="We recounted with different rules to test the ranking. RMHC's share was higher in Q4 than in Q3 under every rule."
          >
            <div className="-mx-1 overflow-x-auto px-1">
              <table className="w-full min-w-[440px] text-[14px]">
                <thead>
                  <tr className="border-b border-line text-left text-[13px] text-ink-3">
                    <th scope="col" className="pb-2 font-medium">Counting rule</th>
                    <th scope="col" className="pb-2 text-right font-medium">RMHC share</th>
                    <th scope="col" className="pb-2 text-right font-medium">Rank</th>
                  </tr>
                </thead>
                <tbody>
                  {p.checks.map((c) => (
                    <tr key={c.key} className="border-b border-line last:border-0">
                      <th scope="row" className={`py-2 pr-3 text-left font-normal ${c.key === "base" ? "font-medium text-ink" : "text-ink-2"}`}>
                        {c.label}
                      </th>
                      <td className="tnum py-2 text-right text-ink">{fmtPct(c.share)}</td>
                      <td className="tnum py-2 text-right text-ink-2">{c.rank} of 7</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Section>
        </div>
        {/* On wide screens the panel fills the row the left column sets, and its list scrolls. */}
        <div className="relative">
          <Section
            title="What drove coverage"
            lede="The stories and campaigns behind the biggest jumps."
            className="flex flex-col xl:absolute xl:inset-0"
            bodyClassName="scroll-panel min-h-0 max-h-[560px] flex-1 overflow-y-auto overscroll-contain pr-2 xl:max-h-none"
            bodyLabel="Stories and campaigns, scrollable"
          >
            <EventsTimeline events={p.events} brands={brands} />
          </Section>
        </div>
      </div>

      <Section id="mentions" title="Every counted mention" lede="Each row links to the original post or article. Filter by organization or search the titles.">
        <MentionsExplorer mentions={p.mentions} brands={brands} />
      </Section>

    </div>
  );
}

function Legacy({ p }: { p: LegacyPeriod }) {
  return (
    <div className="flex flex-col gap-5">
      <PageHeader title={`${p.label} share of voice`} meta={<>{fmtDate(p.start)} to {fmtDate(p.end)}. Earlier estimate of 9 organizations.</>} />
      <LegacyDashboard p={p} />
    </div>
  );
}
