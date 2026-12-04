import type { Metadata } from "next";
import "@fontsource-variable/inter";
import "./globals.css";
import { Sidebar } from "@/components/sidebar";
import { dataset } from "@/lib/data";

export const metadata: Metadata = {
  metadataBase: new URL("https://rmh-sov.vercel.app"),
  title: "Share of voice | Ronald McDonald House Canada",
  description:
    "Quarterly share of voice for Ronald McDonald House Canada and six Canadian charity peers.",
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  const nav = dataset.periods.map((p) => ({
    id: p.id,
    label: p.label,
    legacy: p.kind === "legacy",
  }));
  return (
    <html lang="en-CA" className="h-full antialiased">
      <body className="min-h-full">
        <a href="#main" className="skip-link">
          Skip to content
        </a>
        <div className="mx-auto flex min-h-[100dvh] max-w-[1480px] flex-col lg:flex-row">
          <Sidebar periods={nav} />
          <main id="main" tabIndex={-1} className="min-w-0 flex-1 px-4 pb-16 pt-6 outline-none sm:px-8 lg:pt-10">{children}</main>
        </div>
      </body>
    </html>
  );
}
