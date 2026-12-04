import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { ImageResponse } from "next/og";
import { LOGO_HEART, LOGO_HOUSE, LOGO_VIEWBOX } from "@/components/logo";
import { legacyPeriods, legacyStats, measuredPeriods, periodStats } from "@/lib/data";

export const alt = "RMHC share of voice by quarter";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

const INK = "#17181c";
const INK_3 = "#6b7079";
const CANVAS = "#f3f4f6";
const RMHC = "#f47230";
const RMHC_TINT = "#fbd2bd";

export default async function Image() {
  const files = join(process.cwd(), "node_modules/@fontsource/inter/files");
  const [regular, medium] = await Promise.all([
    readFile(join(files, "inter-latin-400-normal.woff")),
    readFile(join(files, "inter-latin-500-normal.woff")),
  ]);

  const cols = [
    ...legacyPeriods().map((p) => ({ label: p.label, value: legacyStats(p).rmhcShare, legacy: true })),
    ...measuredPeriods().map((p) => ({ label: p.label, value: periodStats(p).rmhcShare, legacy: false })),
  ];
  const max = Math.max(...cols.map((c) => c.value), 1);

  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          background: CANVAS,
          padding: "72px 80px",
          fontFamily: "Inter",
          color: INK,
        }}
      >
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
            <svg width={72} height={72} viewBox={LOGO_VIEWBOX}>
              <path fill="#db0007" d={LOGO_HOUSE} />
              <path fill="#fffde9" d={LOGO_HEART} />
            </svg>
            <div style={{ fontSize: 64, fontWeight: 500, letterSpacing: "-0.02em", lineHeight: 1.05 }}>RMHC share of voice</div>
          </div>
          <div style={{ fontSize: 26, color: INK_3 }}>Ronald McDonald House Canada and six Canadian charities</div>
        </div>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 40, height: 260 }}>
          {cols.map((c) => (
            <div key={c.label} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10, width: 132 }}>
              <div style={{ fontSize: 24, fontWeight: 500 }}>{`${c.value.toFixed(1)}%`}</div>
              <div style={{ width: 84, height: Math.max(8, (c.value / max) * 160), background: c.legacy ? RMHC_TINT : RMHC, borderRadius: "6px 6px 0 0" }} />
              <div style={{ fontSize: 20, color: INK_3 }}>{c.label}</div>
            </div>
          ))}
        </div>
      </div>
    ),
    {
      ...size,
      fonts: [
        { name: "Inter", data: regular, style: "normal", weight: 400 },
        { name: "Inter", data: medium, style: "normal", weight: 500 },
      ],
    },
  );
}
