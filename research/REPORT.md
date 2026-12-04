# RMHC Canada share of voice: Q3 and Q4 2026

Prepared on 02 December 2026. Updated 04 December 2026 for the Tim Hortons Youth Foundation rules. Covers 01 July to 30 September 2026 (Q3) and 01 October to 01 December 2026 (Q4, to date).

## Summary

Ronald McDonald House Canada (RMHC) had an 8.0% share of voice in Q3 2026 and 14.2% in Q4 to 01 December. It ranked fifth of seven in Q3 and third in Q4. We recounted under four other rules: RMHC's Q3 rank ranged from fourth to sixth, its Q4 rank was third or fourth, and its share rose from Q3 to Q4 under every rule.

SickKids counts the SickKids Foundation only, by client decision. Kids Help Phone led Q3 with 31.1%, and SickKids Foundation led Q4 with 29.8%.

RMHC does better in news than on social. In Q4, its 75 news and web mentions put it first for news, and first or second under every rule. On X, RMHC had 6.9% of posts. Corporate gifts drove the Q4 news gain: RBC ($2 million), LNG Canada ($500,000), McCafé Coffee that Cares, and Amazon ($200,000 and a Giving Tuesday match).

| Organization | Q3 mentions | Q3 share | Q4 mentions | Q4 share |
| --- | ---: | ---: | ---: | ---: |
| Kids Help Phone | 374 | 31.1% | 205 | 26.1% |
| SickKids Foundation | 234 | 19.5% | 234 | 29.8% |
| Tim Hortons Youth Foundation | 243 | 20.2% | 3 | 0.4% |
| Make-A-Wish Canada | 109 | 9.1% | 94 | 12.0% |
| RMHC | 96 | 8.0% | 112 | 14.2% |
| UNICEF Canada | 78 | 6.5% | 105 | 13.4% |
| Children's Miracle Network | 67 | 5.6% | 33 | 4.2% |
| Total | 1,201 | | 786 | |

Every count above links to a saved row in `research/` and appears, with its link, on the dashboard.

## Scope and method

A mention is one news story, web page, or public social post, dated inside the quarter, that names the organization in a Canadian context. Counted channels are news and web, X, Bluesky, and Reddit. TikTok, Instagram, YouTube, Threads, LinkedIn, and Facebook were sampled for context, because their search tools return a ranked subset and not every post.

The search terms are fixed in `queries.json`, including French names checked against each organization's own site:

- Make-A-Wish Canada: "Make-A-Wish | Rêves d'enfants Canada". The older name Fais-un-Vœu is no longer used.
- Tim Hortons Foundation Camps: "Les Camps de la fondation Tim Hortons" and "Camps Tim".
- Children's Miracle Network: "Réseau Enfants-Santé".

News and web mentions came from four research agents. Each ran the same query set from `deep-research/PROTOCOL.md` for two organizations and opened each result to confirm its date, subject, and Canadian context. That produced 582 verified rows, plus unique Google News headlines.

Social posts came from Monid data endpoints for X, Reddit, and Google News, and from Bluesky's public search. Collection cost $0.96 in service fees.

The same cleaning rules applied to every organization:

- Duplicate links and reposts were removed.
- Posts that only tag an account, with no other text, were removed.
- One account counts at most 5 times per organization, platform, and quarter.
- Every SickKids mention was read and sorted into foundation or hospital.
- A reviewer checked 968 ambiguous posts by hand. These were SickKids posts that used "sick kids" as an everyday phrase, and RMHC, Make-A-Wish, and CMN posts about chapters outside Canada. The review dropped 343 of them.

## Findings

### RMHC's news share is about three times its social share

RMHC had 12.6% of news and web mentions in Q3 and 23.9% in Q4. Its share of X posts was 4.1% and 6.9%. Local houses generate local news: the Ottawa expansion in July, Willow House funding in BC in September and November, and holiday lighting events in Hamilton, Red Deer, and St. John's. These stories rarely travel to social media.

### Single events decide the middle of the ranking

The Tim Hortons Youth Foundation had 148 posts on X in the two weeks around Camp Day on 15 July, which lifted it to second in Q3. It fell to 0.4% in Q4, because its Q4 coverage was almost all Holiday Smile Cookie, which doesn't count. Kids Help Phone's August appeal about overnight demand put it in 51 news stories that month. In Q4, Make-A-Wish's Trees of Joy event in 12 cities drew 25 news stories. RMHC's Q4 rise came from four corporate gift announcements spread over six weeks.

### Sports teams drive RMHC's social engagement

Posts about the Vancouver Canucks visit to the BC house drew more than half of RMHC's likes, comments, and shares in Q4. The Toronto Marlies and Calgary Flames alumni posted visits and events too. RMHC's share of engagement rose from 2.1% in Q3 to 13.0% in Q4, second only to Kids Help Phone.

### SickKids Foundation volume comes from campaigns and community fundraisers

We read all 2,348 SickKids mentions and kept 468 about the foundation: campaigns such as Heal the Future and SickKids VS, the lottery, corporate gifts, and community fundraisers. Hospital news, such as research, rankings, and staff stories, is left out.

## Limitations

- Search tools cap their results, so every count is a minimum. News search effort wasn't identical for every organization: RMHC had its own research agent, and SickKids was searched under two main names. The dashboard shows RMHC's share under other counting rules for this reason.
- RMHC, Make-A-Wish, and CMN social posts were read one by one, and only posts clearly about the Canadian organization were kept. Their social counts are conservative.
- Tim Hortons Youth Foundation posts count only when they name the foundation or its camps, as the search brief asks. Camp Day posts that don't name either aren't counted.
- At the client's request, Holiday Smile Cookie coverage doesn't count for the Tim Hortons Youth Foundation, even when it names the foundation as a beneficiary. This took 91 mentions out of its Q4 count. Camp Day still counts, because all Camp Day proceeds go to the foundation. Counting Smile Cookie would put RMHC's Q4 share at 12.6%.
- Q4 covers 62 days and Q3 covers 92. Compare the two quarters by share.
- Tim Hortons Foundation Camps began using the name Tim Hortons Youth Foundation in November 2026. Both names now count. The Q3 and Q4 searches used the old names, but every page we found with only the new name was about Holiday Smile Cookie.
- Reddit search stops after about 500 posts, so the SickKids Q3 Reddit count is a minimum.
- Broadcast, print-only, and private social content aren't included.
- Q4 2025 and Q1 2026 figures are earlier AI estimates of 9 organizations. Use them only for direction.

## Recommendations

- Pitch stories about what families save by staying at a house. Local houses already earn news coverage, and cost-of-living stories run often in national outlets.
- Ask corporate partners to post on their own social accounts when they announce gifts. RBC, LNG Canada, and Amazon gifts earned news but few posts.
- Plan more team and athlete visits. They produced most of RMHC's social engagement in Q4.
- Rerun the same queries each quarter. The scripts in `research/social/scripts/` and `research/build_dataset.py` rebuild the dashboard data.

## Sources

The full source list is in `research/deep-research/mentions_*.jsonl` (news and web, with dates and quotes) and `research/social/mentions.csv` (social posts). Key sources:

1. CTV News Ottawa, "Ronald McDonald House in Ottawa doubles capacity", 06 July 2026. https://www.ctvnews.ca/ottawa/article/ronald-mcdonald-house-in-ottawa-doubles-capacity
2. BC Government News, Willow House funding release, 19 September 2026. https://news.gov.bc.ca/releases/2026HLTH0082-001098
3. Newswire, "RBC deepens Ronald McDonald House Canada collaboration with a $2M commitment", 20 October 2026. https://www.newswire.ca/news-releases/rbc-deepens-ronald-mcdonald-house-r-canada-collaboration-with-a-2m-commitment-to-support-families-facing-pediatric-health-crises-804743615.html
4. Lakes District News, "LNG Canada backs expansion of Ronald McDonald House", 17 November 2026. https://burnslakelakesdistrictnews.com/2026/11/17/lng-canada-backs-expansion-of-ronald-mcdonald-house/
5. Newswire, McCafé At-Home Coffee that Cares release, 19 November 2026. https://www.newswire.ca/news-releases/every-cup-helps-families-stay-together-mccafe-at-home-s-coffee-that-cares-returns-865937650.html
6. About Amazon Canada, holiday commitment to Ronald McDonald Houses, 24 November 2026. https://www.aboutamazon.ca/news/community/amazon-commits-200-000-to-support-families-spending-the-holidays-at-ronald-mcdonald-houses-across-canada-with-free-toy-shops-movie-screenings-and-a-100-000-giving-tuesday-donation-match
7. Tim Hortons, Camp Day results, 21 July 2026. https://news.timhortons.ca/en/articles/tim-hortons--camp-day--raised--12-7-million-for-tim-hortons-foun
8. CTV News, Kids Help Phone message spike, August 2026. https://www.ctvnews.ca/atlantic/article/the-most-anxious-generation-kids-help-phone-sees-spike-in-messages-from-maritime-children
9. Travelweek, TravelBrands annual SickKids Day, 30 July 2026. https://www.travelweek.ca/news/retailers/its-back-and-its-today-travelbrands-annual-sickkids-day-returns/
10. Newswire, SickKids Foundation Heal the Future campaign, 02 November 2026. https://www.newswire.ca/news-releases/sickkids-foundation-launches-the-world-s-largest-paediatric-health-care-campaign-to-accelerate-precision-child-health-877786611.html
11. Newswire, UNICEF Canada national poll and Care Hard launch, 29 September 2026. https://www.newswire.ca/news-releases/new-unicef-canada-poll-finds-canadians-want-country-to-show-up-for-the-world-s-children-amid-global-uncertainty-891009184.html
12. GlobeNewswire, Walmart Canada Spark a Miracle launch, 01 December 2026. https://www.globenewswire.com/news-release/2026/12/01/3413114/0/en/walmart-canada-launches-annual-spark-a-miracle-campaign-for-children-s-miracle-network.html
13. Make-A-Wish Rêves d'enfants Canada, French site. https://revesdenfants.ca
14. Children's Hospital Foundations of Canada, French page for Réseau Enfants-Santé. https://childrenshospitals.ca/fr/%C3%A0-propos-de-nous-/r%C3%A9seau-miracle-pour-les-enfants/
