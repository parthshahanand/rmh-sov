"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Calendar, EvidenceBox, LayoutDashboard } from "@/components/icons";
import { Logo } from "@/components/logo";

type NavPeriod = { id: string; label: string; legacy: boolean };

function NavLink({
  href,
  active,
  children,
}: {
  href: string;
  active: boolean;
  children: React.ReactNode;
}) {
  return (
    <Link
      href={href}
      aria-current={active ? "page" : undefined}
      className={`press touch-target group flex shrink-0 items-center gap-2.5 whitespace-nowrap rounded-lg px-3 py-2 text-[14px] font-medium ${
        active ? "bg-surface text-ink shadow-[0_0_0_1px_rgb(var(--ink-rgb)/0.08),0_1px_2px_rgb(var(--ink-rgb)/0.12)]" : "text-ink-2 hover:bg-surface/70 hover:text-ink"
      }`}
    >
      {children}
    </Link>
  );
}

export function Sidebar({ periods }: { periods: NavPeriod[] }) {
  const path = usePathname();
  const measured = periods.filter((p) => !p.legacy);
  const legacy = periods.filter((p) => p.legacy);

  return (
    <aside className="border-line lg:sticky lg:top-0 lg:h-[100dvh] lg:w-[248px] lg:shrink-0 lg:border-r">
      <div className="flex h-full flex-col gap-6 px-4 py-5 lg:px-4 lg:py-8">
        <Link href="/" className="flex items-center gap-2.5 px-2">
          <Logo size={32} className="shrink-0" />
          <span className="leading-tight">
            <span className="block text-[14px] font-medium text-ink">Share of voice</span>
            <span className="block text-[12px] text-ink-3">RMHC Canada</span>
          </span>
        </Link>

        <nav aria-label="Reports" className="flex flex-row gap-1 overflow-x-auto lg:flex-col lg:overflow-visible">
          <NavLink href="/" active={path === "/"}>
            <LayoutDashboard size={18} aria-hidden="true" />
            All quarters
          </NavLink>

          <p className="hidden px-3 pb-1 pt-4 text-[12px] font-medium text-ink-3 lg:block">Counted</p>
          {measured.map((p) => (
            <NavLink key={p.id} href={`/q/${p.id}`} active={path === `/q/${p.id}`}>
              <Calendar size={18} aria-hidden="true" />
              <span className="whitespace-nowrap">{p.label}</span>
            </NavLink>
          ))}

          <p className="hidden px-3 pb-1 pt-4 text-[12px] font-medium text-ink-3 lg:block">Earlier estimates</p>
          {legacy.map((p) => (
            <NavLink key={p.id} href={`/q/${p.id}`} active={path === `/q/${p.id}`}>
              <EvidenceBox size={18} aria-hidden="true" />
              <span className="whitespace-nowrap">{p.label}</span>
            </NavLink>
          ))}

        </nav>
      </div>
    </aside>
  );
}
