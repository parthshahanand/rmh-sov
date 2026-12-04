export const fmtInt = (n: number) => n.toLocaleString("en-CA");

export const fmtPct = (n: number, digits = 1) => `${n.toFixed(digits)}%`;

export const fmtCompact = (n: number) =>
  n >= 10000
    ? new Intl.NumberFormat("en-CA", { notation: "compact", maximumFractionDigits: 1 }).format(n)
    : fmtInt(n);

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const pad = (d: number) => String(d).padStart(2, "0");

export const fmtDate = (iso: string) => {
  const [y, m, d] = iso.split("-").map(Number);
  return `${pad(d)} ${MONTHS[m - 1]} ${y}`;
};

export const fmtShortDate = (iso: string) => {
  const [, m, d] = iso.split("-").map(Number);
  return `${pad(d)} ${MONTHS[m - 1].slice(0, 3)}`;
};

export const brandColor = (id: string) => `var(--s-${id})`;

export function shares<K extends string>(counts: Record<K, number>) {
  const total = Object.values<number>(counts).reduce((a, b) => a + b, 0);
  const out = {} as Record<K, number>;
  for (const k of Object.keys(counts) as K[]) out[k] = total ? (100 * counts[k]) / total : 0;
  return { total, pct: out };
}
