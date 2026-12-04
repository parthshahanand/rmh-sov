import type { ReactNode } from "react";

export function PageHeader({ title, meta, children }: { title: string; meta?: ReactNode; children?: ReactNode }) {
  return (
    <header className="mb-6 flex flex-col gap-4 sm:mb-8 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 className="text-[28px] font-medium leading-tight tracking-[-0.02em] text-ink sm:text-[32px]">{title}</h1>
        {meta && <p className="mt-1.5 text-[14px] text-ink-3">{meta}</p>}
      </div>
      {children}
    </header>
  );
}

export function Section({
  title,
  lede,
  children,
  className = "",
  bodyClassName = "",
  bodyLabel,
  id,
}: {
  title: string;
  lede?: ReactNode;
  children: ReactNode;
  className?: string;
  /** Classes for the content wrapper, e.g. to make it scroll. */
  bodyClassName?: string;
  /** Set when the body scrolls, so keyboard users can focus and scroll it. */
  bodyLabel?: string;
  id?: string;
}) {
  return (
    <section id={id} aria-labelledby={id ? `${id}-h` : undefined} className={`card p-5 sm:p-6 ${className}`}>
      <h2 id={id ? `${id}-h` : undefined} className="text-[16px] font-medium text-ink">
        {title}
      </h2>
      {lede && <p className="mt-1 max-w-[70ch] text-[13px] leading-relaxed text-ink-3">{lede}</p>}
      <div
        className={`mt-5 ${bodyClassName}`}
        {...(bodyLabel ? { role: "region", "aria-label": bodyLabel, tabIndex: 0 } : {})}
      >
        {children}
      </div>
    </section>
  );
}

export function StatTile({
  label,
  value,
  sub,
  hero,
}: {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  hero?: boolean;
}) {
  return (
    <div className="card flex flex-col justify-between p-5">
      <p className="text-[13px] text-ink-2">{label}</p>
      <p
        className={`mt-3 font-medium tracking-[-0.02em] text-ink ${hero ? "text-[48px] leading-none" : "text-[30px] leading-none"}`}
      >
        {value}
      </p>
      {sub && <p className="mt-2.5 text-[13px] text-ink-3">{sub}</p>}
    </div>
  );
}

export function Note({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "legacy" }) {
  return (
    <div
      className="flex flex-col gap-2 rounded-[10px] p-4 text-[14px] leading-relaxed"
      style={tone === "legacy" ? { background: "var(--legacy-tint)", color: "var(--ink)" } : { background: "var(--surface)", color: "var(--ink-2)" }}
    >
      {children}
    </div>
  );
}
