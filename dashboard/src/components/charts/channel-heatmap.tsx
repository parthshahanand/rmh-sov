import type { Brand, BrandId, Channel } from "@/lib/types";
import { fmtInt, fmtPct, shares } from "@/lib/format";
import { ChannelLogo, channelLabel } from "@/components/channel-logo";

const STEPS = [1, 2, 3, 4, 5, 6, 7, 8].map((n) => `var(--seq-${n})`);
const DARK_TEXT_UNTIL = 4;

function step(pct: number) {
  if (pct <= 0) return -1;
  return Math.min(STEPS.length - 1, Math.floor(pct / 12.5));
}

export function ChannelHeatmap({
  brands,
  byChannel,
}: {
  brands: Brand[];
  byChannel: Partial<Record<Channel, Record<BrandId, number>>>;
}) {
  const channels = (Object.keys(byChannel) as Channel[]).filter((c) => {
    const row = byChannel[c]!;
    return Object.values(row).some((v) => v > 0);
  });
  const cols = channels.map((c) => ({ c, ...shares(byChannel[c]!) }));

  return (
    <div className="-mx-1 overflow-x-auto px-1">
      <table className="w-full min-w-[640px] border-separate border-spacing-[2px] text-[13px]">
        <caption className="sr-only">Share of mentions by organization and channel, in percent of each channel</caption>
        <thead>
          <tr>
            <th scope="col" className="w-[170px] pb-2 text-left font-medium text-ink-3">
              Organization
            </th>
            {cols.map(({ c, total }) => (
              <th key={c} scope="col" className="pb-2 text-center font-medium text-ink-3">
                <span className="flex flex-col items-center gap-1">
                  <ChannelLogo channel={c} size={14} />
                  <span>{channelLabel(c)}</span>
                  <span className="tnum text-[11px] font-normal">n={fmtInt(total)}</span>
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {brands.map((b) => (
            <tr key={b.id}>
              <th
                scope="row"
                className={`pr-3 text-left font-normal ${b.focus ? "font-medium text-ink" : "text-ink-2"}`}
              >
                <span className="flex items-center gap-2">
                  <span aria-hidden="true" className="size-2 shrink-0 rounded-full" style={{ background: `var(--s-${b.id})` }} />
                  <span className="truncate">{b.short}</span>
                </span>
              </th>
              {cols.map(({ c, pct }) => {
                const v = pct[b.id] ?? 0;
                const s = step(v);
                const raw = byChannel[c]![b.id] ?? 0;
                return (
                  <td
                    key={c}
                    title={`${b.short} on ${channelLabel(c)}: ${fmtPct(v)} (${fmtInt(raw)} mentions)`}
                    className={`tnum h-9 rounded-[4px] text-center ${b.focus ? "outline outline-1 outline-offset-[-1px] outline-[var(--s-rmhc)]" : ""}`}
                    style={{
                      background: s < 0 ? "var(--surface-2)" : STEPS[s],
                      color: s < 0 ? "var(--ink-3)" : s < DARK_TEXT_UNTIL ? "var(--on-fill-dark)" : "var(--on-fill-light)",
                    }}
                  >
                    {raw === 0 ? "0" : v < 1 ? "<1%" : `${Math.round(v)}%`}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
