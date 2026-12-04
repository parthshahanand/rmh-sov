# News and web mention protocol (deep research, Canada)

Same protocol for every brand so counts are comparable. Brand definitions, phrases, French names, and disambiguation rules: `../queries.json`.

## Periods
- 2026-Q3: 2026-07-01 to 2026-09-30
- 2026-Q4: 2026-10-01 to 2026-12-01

## Fixed query set per brand per period
Run every template below for each brand and period. Do not add extra queries for one brand only. If you add a template, add it for all brands in your group and note it.

Tool: `search search -q "<query>" -m news --json -c 20` and `search search -q "<query>" --json -c 20` (general web), via Bash. Output is JSON with `data.results[]` (url, title, snippet, provider). Dates are often missing.

For each brand, for each period, for each month in the period (Q3: July, August, September 2026. Q4: October, November 2026, plus "December 1 2026"):
1. news mode: `"<primary exact phrase>" <Month> 2026`
2. news mode: `"<primary exact phrase>" Canada <Month> 2026`
3. web mode: `"<primary exact phrase>" <Month> 2026 site:.ca`
Plus once per period:
4. news mode: `"<french phrase>" 2026` (each French phrase)
5. news mode: `"<primary exact phrase>" campaign 2026`, `"<primary exact phrase>" donation 2026`, `"<primary exact phrase>" fundraiser 2026`
6. web mode: `"<primary exact phrase>" newswire.ca 2026` and `"<primary exact phrase>" cision 2026` (press releases)

## Verify each candidate URL
- Confirm the publish date is inside the period. Use the snippet date, the URL date, or fetch the page (`search search -q "<url>" -m extract --json` or WebFetch/web-fetch). If the date can't be confirmed, keep the row with `date_confidence: "unverified"`; it is excluded from counts.
- Confirm the page actually names the brand (not a loose match).
- Confirm it is Canadian: Canadian outlet, Canadian place, or Canadian chapter, per the brand's disambiguation rule.
- Deduplicate by canonical URL (strip query strings, `amp`, trailing slashes). Syndicated copies of the same wire story on different outlets each count as separate mentions, but tag `syndicated_of` with the original URL.

## Output (append-only JSONL, one object per URL)
File: `mentions_<group>.jsonl` in this folder.
```json
{"brand_id":"rmhc","period":"2026-Q3","url":"https://...","outlet":"CTV News Ottawa","outlet_type":"national_news|regional_news|trade|press_release|government|blog|brand_owned|partner_corporate|other","title":"...","published":"2026-07-13","date_confidence":"verified|unverified","language":"en|fr","canada_ok":true,"mention_type":"feature|passing|resource_footer|partner_promo|event_listing","event_tag":"short slug of the campaign or story, e.g. ottawa-house-expansion","quote":"<=25 word excerpt showing the brand mention","query":"the query that found it"}
```

## Also return
- `events_<group>.md`: per brand per period, the 3 to 6 events or campaigns that drove the most coverage, each with date, 1-sentence description, and supporting URLs from the JSONL.
- A short note of any brand whose results looked capped or noisy.

Never estimate counts. Only list URLs you saw.
