import { siBluesky, siFacebook, siInstagram, siReddit, siThreads, siTiktok, siX, siYoutube } from "simple-icons";
import type { Channel } from "@/lib/types";
import { Globe, Newspaper } from "@/components/icons";

const LOGOS: Partial<Record<Channel, { path: string }>> = {
  x: siX,
  tiktok: siTiktok,
  reddit: siReddit,
  youtube: siYoutube,
  threads: siThreads,
  instagram: siInstagram,
  facebook: siFacebook,
  bluesky: siBluesky,
};

const LABELS: Record<Channel, string> = {
  news: "News and web",
  x: "X",
  tiktok: "TikTok",
  reddit: "Reddit",
  youtube: "YouTube",
  threads: "Threads",
  instagram: "Instagram",
  facebook: "Facebook",
  linkedin: "LinkedIn",
  bluesky: "Bluesky",
};

export const channelLabel = (c: Channel) => LABELS[c] ?? c;

export function ChannelLogo({ channel, size = 16 }: { channel: Channel; size?: number }) {
  if (channel === "news") return <Newspaper size={size} aria-hidden="true" className="text-ink-2" />;
  const logo = LOGOS[channel];
  if (!logo) return <Globe size={size} aria-hidden="true" className="text-ink-2" />;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" className="fill-[var(--ink-2)]">
      <path d={logo.path} />
    </svg>
  );
}
