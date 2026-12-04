export type BrandId =
  | "sickkids"
  | "rmhc"
  | "makeawish"
  | "timscamps"
  | "khp"
  | "cmn"
  | "unicef";

export type Brand = {
  id: BrandId;
  name: string;
  short: string;
  french?: string;
  terms: string[];
  focus?: boolean;
};

export type Channel =
  | "news"
  | "x"
  | "tiktok"
  | "reddit"
  | "youtube"
  | "threads"
  | "instagram"
  | "facebook"
  | "linkedin"
  | "bluesky";

export type ChannelCoverage = {
  channel: Channel;
  label: string;
  method: string;
  status: "counted" | "sampled" | "skipped";
  note: string;
};

export type Mention = {
  brand: BrandId;
  channel: Channel;
  date: string;
  title: string;
  outlet: string;
  url: string;
  engagement?: number;
  type?: string;
};

export type KeyEvent = {
  brand: BrandId;
  date: string;
  title: string;
  summary: string;
  urls: string[];
};

export type MeasuredPeriod = {
  id: string;
  kind: "measured";
  label: string;
  short: string;
  start: string;
  end: string;
  partial: boolean;
  totals: Record<BrandId, number>;
  byChannel: Partial<Record<Channel, Record<BrandId, number>>>;
  engagement: Record<BrandId, number>;
  weekly: { week: string; counts: Record<BrandId, number> }[];
  events: KeyEvent[];
  checks: { key: string; label: string; share: number; rank: number; newsShare: number }[];
  mentions: Mention[];
  summary: { headline: string; body: string[] };
};

export type LegacyRow = {
  id: string;
  name: string;
  tracked: boolean;
  quarter: number;
  months: Record<string, number>;
  sentiment: { pos: number; neu: number; neg: number };
};

export type LegacyPeriod = {
  id: string;
  kind: "legacy";
  label: string;
  short: string;
  start: string;
  end: string;
  months: string[];
  rows: LegacyRow[];
  totalChange: string;
  netSentiment: number;
  sectorSentiment: number;
  highlight: { title: string; body: string };
  trend: { unit: string; labels: string[]; series: { id: string; name: string; values: number[] }[] };
  channels: { labels: string[]; rmhc: number[]; avg: number[] };
  insights: Record<string, string[]>;
};

export type Period = MeasuredPeriod | LegacyPeriod;

export type Dataset = {
  generated: string;
  brands: Brand[];
  periods: Period[];
  coverage: ChannelCoverage[];
  caveats: string[];
};
