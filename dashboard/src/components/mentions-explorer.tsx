"use client";

import { useDeferredValue, useMemo, useState } from "react";
import { SegmentedControl, SegmentedControlIndicator, SegmentedControlItem } from "@ui-sdk/react/segmented-control";
import type { Brand, Mention } from "@/lib/types";
import { fmtDate, fmtInt } from "@/lib/format";
import { ChannelLogo } from "@/components/channel-logo";
import { ExternalLink, Search } from "@/components/icons";

const PAGE = 25;

export function MentionsExplorer({ mentions, brands }: { mentions: Mention[]; brands: Brand[] }) {
  const [brand, setBrand] = useState<string>("all");
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(PAGE);
  const q = useDeferredValue(query.trim().toLowerCase());

  const filtered = useMemo(
    () =>
      mentions.filter(
        (m) =>
          (brand === "all" || m.brand === brand) &&
          (!q || `${m.title} ${m.outlet}`.toLowerCase().includes(q)),
      ),
    [mentions, brand, q],
  );
  const name = (id: string) => brands.find((b) => b.id === id)?.short ?? id;

  return (
    <div>
      <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
        <div className="-mx-1 overflow-x-auto px-1 pb-1">
          <SegmentedControl
            aria-label="Organization"
            value={brand}
            onValueChange={(v) => {
              setBrand(v ?? "all");
              setLimit(PAGE);
            }}
          >
            <SegmentedControlIndicator />
            <SegmentedControlItem value="all">All</SegmentedControlItem>
            {brands.map((b) => (
              <SegmentedControlItem key={b.id} value={b.id}>
                {b.short}
              </SegmentedControlItem>
            ))}
          </SegmentedControl>
        </div>
        <div className="flex gap-2">
          <div className="relative">
            <label className="sr-only" htmlFor="mention-search">
              Search titles and outlets
            </label>
            <Search size={16} aria-hidden="true" className="pointer-events-none absolute start-2.5 top-1/2 -translate-y-1/2 text-ink-3" />
            <input
              id="mention-search"
              type="search"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setLimit(PAGE);
              }}
              placeholder="Search titles and outlets"
              className="well h-9 w-[220px] ps-8 pe-2.5 text-[13px] placeholder:text-ink-3"
            />
          </div>
        </div>
      </div>

      <p className="mt-3 text-[13px] text-ink-3" aria-live="polite">
        Showing {fmtInt(Math.min(limit, filtered.length))} of {fmtInt(filtered.length)} mentions
      </p>

      {filtered.length === 0 ? (
        <div className="mt-4 rounded-[10px] bg-canvas p-8 text-center text-[14px] text-ink-2">
          No mentions match these filters. Clear the search or pick another organization.
        </div>
      ) : (
        <ul className="mt-3 divide-y-[0.5px] divide-[var(--line-strong)]">
          {filtered.slice(0, limit).map((m) => (
            <li key={`${m.channel}-${m.url}-${m.brand}`} className="grid grid-cols-[20px_1fr_auto] items-start gap-3 py-3">
              <span className="pt-0.5">
                <ChannelLogo channel={m.channel} size={16} />
              </span>
              <span className="min-w-0">
                <a
                  href={m.url}
                  target="_blank"
                  rel="noreferrer noopener"
                  className="group line-clamp-2 text-[14px] text-ink decoration-line-strong underline-offset-2 hover:underline"
                >
                  {m.title || m.url}
                  <ExternalLink size={13} aria-hidden="true" className="ml-1 inline -translate-y-px text-ink-3" />
                </a>
                <span className="mt-0.5 flex flex-wrap items-center gap-x-2 text-[12px] text-ink-3">
                  <span className="flex items-center gap-1">
                    <span aria-hidden="true" className="size-1.5 rounded-full" style={{ background: `var(--s-${m.brand})` }} />
                    {name(m.brand)}
                  </span>
                  <span>{m.outlet}</span>
                  {m.engagement ? <span className="tnum">{fmtInt(m.engagement)} engagements</span> : null}
                </span>
              </span>
              <span className="tnum whitespace-nowrap pt-0.5 text-[12px] text-ink-3">{fmtDate(m.date)}</span>
            </li>
          ))}
        </ul>
      )}

      {filtered.length > limit && (
        <button
          type="button"
          onClick={() => setLimit((l) => l + PAGE * 2)}
          className="card press touch-target mt-3 h-9 px-3.5 text-[13px] font-medium text-ink hover:bg-surface-2"
        >
          Show more
        </button>
      )}
    </div>
  );
}
