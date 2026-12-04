# Handoff: RMHC Canada share of voice dashboard

Written 02 December 2026. Read this first, then the files it points to.

## What this project is

A Next.js dashboard that shows share of voice for Ronald McDonald House Canada (RMHC) against six Canadian charities, every quarter, in one place. It replaces two separate AI-generated Netlify dashboards. The client asked for Q3 2026 and Q4 2026 to date. The email thread with the client is in `previous correspondence.md`.

- Live: https://rmh-sov.vercel.app (domain set by the user on 03 December 2026; rmhc-share-of-voice-chi.vercel.app is the project's default alias) (public, unlisted, `robots.txt` disallows all, pages set `noindex`).
- Vercel project: `rmhc-share-of-voice` in the `parth-shahanands-projects` team, linked in `dashboard/.vercel/`. Moved there on 03 December 2026; the old address (rmhc-share-of-voice.vercel.app) belongs to a team this login cannot reach and still shows the 02 December version. Deploy with `vercel deploy --prod --yes` from `dashboard/`. Sign in to the CLI as `parthshahanand`. A `VERCEL_TOKEN` environment variable overrides that sign-in and belongs to another account, so unset it for the deploy (`env -u VERCEL_TOKEN` in Git Bash). If the link points at the wrong team, relink with `vercel link --yes --project rmhc-share-of-voice --scope parth-shahanands-projects`.
- GitHub: https://github.com/parthshahanand/rmh-sov (branch `main`).

## Where things are

| Path | What it holds |
| --- | --- |
| `dashboard/` | The Next.js 16.5 app (App Router, Tailwind 4, UI SDK, static export of every route) |
| `dashboard/src/data/sov.json` | Generated dataset the app reads. Never edit by hand. |
| `research/build_dataset.py` | Builds `sov.json` from every source below. Run it after any data change. |
| `research/queries.json` | Fixed search terms per organization, with a dated change log. Version 1.2. |
| `research/deep-research/` | News and web mentions (`mentions_*.jsonl`), events (`events_*.md`), and the search protocol (`PROTOCOL.md`) |
| `research/social/` | Monid social collection: `mentions.csv`, `summary.json`, `run_log.jsonl`, and the scripts that made them |
| `research/review/` | Human-style review decisions: `decisions.json` (968 ambiguous posts) and `sickkids_foundation.json` (2,348 SickKids rows) |
| `research/copy.json` | All dashboard prose: quarter summaries, events, caveats. Written in the user's house style. |
| `research/legacy_full.json` | The two earlier dashboards' data, months, charts, and notes, rebuilt exactly from their HTML |
| `research/sensitivity.py`, `checks.json` | Recounts under four other rules. Feeds the "How much the result moves" table. |
| `research/REPORT.md` | The written research report with current numbers and sources |
| `rmhc2025q4/`, `rmhc2026q1/` | The original dashboards and AI drafts. Source material only. |
| `design references/` | The user's visual references for the dashboard |
| `.claude/skills/` | 48 design skills installed at project level (see below) |

## Rebuild and deploy

From the project root:

```
python -X utf8 research/sensitivity.py
python -X utf8 research/build_dataset.py
cd dashboard && npm run build && vercel deploy --prod --yes
```

Run `sensitivity.py` before `build_dataset.py`, because the build reads `checks.json`. After a deploy, a new route can return a cached 404 for a minute. Retry with a query string before you debug.

## Decisions the user made

Don't reopen these without asking.

- **Brand set:** RMHC plus SickKids Foundation, Make-A-Wish Canada, UNICEF Canada, Tim Hortons Youth Foundation (formerly Tim Hortons Foundation Camps), Kids Help Phone, and Children's Miracle Network (Canada). Food Banks Canada and Canadian Red Cross appear only in the two earlier quarters.
- **SickKids counts the foundation only.** Hospital news (research, rankings, staff, buildings) is excluded. Every SickKids row is classified in `research/review/sickkids_foundation.json`. New rows with no decision are dropped by the build, so a new quarter needs a new review pass.
- **Earlier quarters (Q4 2025, Q1 2026) stay as the figures the client saw.** They are recreated inside the app, with month filters and every original chart. Their warning notices were removed on request. Note texts were corrected so they match the old charts' own numbers.
- **Q2 2026 is not measured.** It shows as a gap.
- **The method page was removed** at the user's request. The search-term table and the "repeat this next quarter" guide went with it.
- **Monid budget:** $5 cap for testing. Spend so far is $0.96 of it.
- **Public unlisted link**, not password protected.
- **Light theme only**, to match the references.
- **Tim Hortons Youth Foundation** (client, 04 December 2026): show the new name, count both names, and leave out Holiday Smile Cookie coverage even when it names the foundation. Camp Day still counts. Chart label is "Tims Youth Foundation"; earlier quarters keep "Tims Camps".

## Counting rules

These rules live in code, not in a separate spec:

- Counted channels: news and web, X, Bluesky, and Reddit (`COUNTED` in `build_dataset.py`). TikTok, Instagram, YouTube, Threads, LinkedIn, and Facebook are samples, because their search returns a ranked subset. They are collected but don't count.
- News rows count only with `date_confidence: verified`, Canadian context, and, for UNICEF Canada, the phrase in the article text (`brand_phrase != site_chrome_only`).
- Dedupe by brand and normalized URL. Google News rows use redirect links, so they are also checked against headlines already counted. Syndicated copies on different sites still count separately.
- Social: drop posts that only tag accounts, and cap each account at 5 posts per brand, platform, and quarter.
- Tims social posts must name the foundation or camps (`TIMS_NAMED`, old and new names). "Camp Day" alone doesn't count, per the client's exact-name instruction.
- Tims rows about Holiday Smile Cookie are dropped (`is_smile`): Smile Cookie event tags, "Smile Cookie" or "Biscuit sourire" in the text, any "cookie" mention dated November or December, and Google News headlines matching a tagged row. Drops are in `counts_report.json` under `tims_smile_cookie_drops`.
- RMHC, Make-A-Wish, and CMN social posts were read one by one and kept only when clearly Canadian (`review/decisions.json`).
- Month-only dates count in totals but not in the weekly chart.

## Open items

1. **Remaining "estimate" labels.** The user removed the warnings from the earlier quarters. Still present: the "Earlier estimate of 9 organizations" line under the title, the "Earlier estimates" sidebar group, the overview's closing note, and "Modelled by AI research tools" on single-month views. The user hasn't said whether these go too.
2. **Tims search terms for the rerun.** `queries.json` v1.3 adds the new names, but Q3 and Q4 were collected with the old names. Include them in the full Q4 rerun. Smile Cookie week ran 30 November to 06 December, so expect many new rows that `is_smile` should drop; spot-check them. A Dose.ca hockey page (Google News row, 01 December) still counts for Tims and may be a false positive.
3. **Sampled platforms.** The user asked why only X, Reddit, and Bluesky count. The other six platforms are in `research/social/mentions.csv`. Showing them as a separate "sample" section was offered and not answered.
4. **Q4 2026 is partial** (01 October to 01 December). Rerun collection after 31 December for the full quarter.
5. **react-bits** wasn't installed. The repo failed to clone twice, and it's a component library rather than a skill.

## Next quarter runbook

1. Add the period to `research/queries.json` under `periods`.
2. News: run the protocol in `research/deep-research/PROTOCOL.md` for every brand with equal effort. One agent per brand pair worked well. Give each agent its own scratch folder, because shared folders collided last time.
3. Social: the Monid scripts in `research/social/scripts/` hard-code the start date (01 July 2026) and starting balance. Change both first. Use `MSYS_NO_PATHCONV=1` in Git Bash, or PowerShell, or endpoint paths get mangled.
4. Review: export new SickKids rows with `SOV_DUMP_SICKKIDS=1` and new ambiguous posts, then classify them as before.
5. Write the quarter's summary and events in `research/copy.json`, using the three-pass edit below.
6. Run the sensitivity checks, rebuild, check in the browser, and deploy.

## Gotchas

- This Next.js version differs from older ones. Read `dashboard/node_modules/next/dist/docs/` before using an API. `cacheComponents` is off on purpose: it broke `usePathname` in the sidebar during prerender.
- `dashboard/vercel.json` sets `"framework": "nextjs"`. Without it, Vercel served only static files and every route returned 404.
- `src/lib/data-client.ts` exists so client components don't bundle the 1.3 MB `sov.json`. Keep client-side helpers there.
- The link preview image (`src/app/opengraph-image.tsx`) reads Inter from `@fontsource/inter` as `.woff`, because the renderer can't read `.woff2`.
- Colours are `oklch()` tokens in `src/app/globals.css`. Chart colours follow the dataviz skill's validated categorical order. Don't reorder them.
- The impeccable skill's launcher downloads and runs an external program, so it wasn't run. Use its reference files directly. Hallmark's `install.mjs` and `install-hook.mjs` write to global Claude settings, so they weren't run either. Its `scripts/sloplint.mjs` is read-only and safe.

## Writing rules

All visible copy goes through three passes: `clean-writing`, then `humanizer`, then `stop-slop`. Canadian spelling, dates as "04 June 2026", no dashes, sentence case, and no claim without a count behind it. Check every number in prose against `research/counts_report.json` or `checks.json` before you ship it.

## Suggested skills

- `clean-writing`, `humanizer`, `stop-slop`: every piece of copy, in that order.
- `dataviz`: before you add or change any chart.
- `tactile-design` and `impeccable` (read its `reference/` files): any UI change. The dashboard already follows both.
- `good-css` and `modern-web-guidance`: any CSS change.
- `ui-sdk`: any interactive control. It lives in `dashboard/.claude/skills/`.
- `better-accessibility` and `better-typography`: review before shipping UI.
- `deep-research`: collecting news and web mentions for a new quarter.
- `monid`: collecting social posts.
- `remove-animations` or `better-motion`: before you add any motion. Data charts don't animate.
- `grilling`: if the scope of a new quarter is unclear.
