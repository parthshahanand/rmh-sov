import type { Brand, KeyEvent } from "@/lib/types";
import { fmtShortDate } from "@/lib/format";
import { ExternalLink } from "@/components/icons";

export function EventsTimeline({ events, brands }: { events: KeyEvent[]; brands: Brand[] }) {
  const sorted = [...events].sort((a, b) => a.date.localeCompare(b.date));
  const name = (id: string) => brands.find((b) => b.id === id)?.short ?? id;

  return (
    <ol className="relative ml-[5px] border-l border-line">
      {sorted.map((e, i) => (
        <li key={`${e.brand}-${e.date}-${e.title}`} className="relative pb-5 pl-5 last:pb-0">
          <span
            aria-hidden="true"
            className="absolute -left-[5px] top-[6px] size-[9px] rounded-full ring-2 ring-[var(--surface)]"
            style={{ background: `var(--s-${e.brand})` }}
          />
          <div className="flex flex-wrap items-baseline gap-x-2">
            <span className="tnum text-[12px] text-ink-3">{fmtShortDate(e.date)}</span>
            <span className={`text-[12px] ${e.brand === "rmhc" ? "font-medium text-ink" : "text-ink-2"}`}>{name(e.brand)}</span>
          </div>
          <p className="mt-0.5 text-[14px] font-medium text-ink">{e.title}</p>
          <p className="mt-0.5 max-w-[62ch] text-[13px] leading-relaxed text-ink-2">{e.summary}</p>
          {e.urls.length > 0 && (
            <p className="mt-1 flex flex-wrap gap-x-3 text-[12px]">
              {e.urls.slice(0, 3).map((u) => (
                <a key={u} href={u} target="_blank" rel="noreferrer noopener" className="inline-flex items-center gap-1 text-ink-3 hover:text-ink">
                  {new URL(u).hostname.replace(/^www\./, "")}
                  <ExternalLink size={12} aria-hidden="true" />
                </a>
              ))}
            </p>
          )}
        </li>
      ))}
    </ol>
  );
}
