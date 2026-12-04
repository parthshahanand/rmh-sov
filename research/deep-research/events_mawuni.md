# Events and campaigns: group mawuni (Make-A-Wish Canada, UNICEF Canada)

Retrieval date: 2026-12-02. Source rows: `mentions_mawuni.jsonl` (news and web only). Counts use rows with `date_confidence: "verified"` only.

## Verified row counts

| Brand | Period | Verified rows | Brand-owned (makeawish.ca, revesdenfants.ca, unicef.ca) | Earned and other | Unverified rows (excluded) |
|---|---|---|---|---|---|
| Make-A-Wish Canada | 2026-Q3 | 45 | 8 | 37 | 17 |
| Make-A-Wish Canada | 2026-Q4 (to Dec 1) | 55 | 5 | 50 | 21 |
| UNICEF Canada, strict (phrase "UNICEF Canada" in body text, `brand_phrase: in_text`) | 2026-Q3 | 8 | 2 | 6 | 0 |
| UNICEF Canada, strict | 2026-Q4 (to Dec 1) | 19 | 9 | 10 | 1 |
| UNICEF Canada, inclusive (adds global UNICEF statements republished on unicef.ca) | 2026-Q3 | 42 | 36 | 6 | 0 |
| UNICEF Canada, inclusive | 2026-Q4 (to Dec 1) | 41 | 31 | 10 | 1 |

Use the strict UNICEF Canada count by default. The brief excludes global UNICEF stories that do not use the phrase "UNICEF Canada". unicef.ca republishes global statements (Sudan, Gaza, Ukraine, Ebola, and others) with "UNICEF Canada" only in the site title or breadcrumb. Those rows stay in the JSONL with `brand_phrase: "site_chrome_only"` (34 in Q3, 22 in Q4) so you can choose. Same-article URL aliases (newswire.ca English and French paths, archive URLs, CTV regional mirrors, feedzop editions, and others) are merged into one row, with the extra URLs listed in `alias_urls`.

## French name finding (Make-A-Wish)

The current French name is **Rêves d'enfants Canada**, styled "Make-A-Wish | Rêves d'enfants Canada". It is not "Fais-un-Vœu Canada".

Evidence:
- https://revesdenfants.ca/ : the page title is "Rêves d'enfants Canada". The FR link on makeawish.ca points to revesdenfants.ca. Fetching https://makeawish.ca/fr returned the English page.
- https://revesdenfants.ca/a-propos/ : "Depuis 40 ans, Make-A-Wish | Rêves d'enfants Canada…"
- https://revesdenfants.ca/region/quebec : the Quebec chapter is "Région du Québec - Rêves d'enfants Canada". There is no separate "Fais-un-Vœu Québec" name.
- Third parties in 2026 use the new name. Canada Post (2026-09-03) wrote "Make-A-Wish | Rêves d'enfants Canada". The RCMP French release (grc.ca, 2026-12-01) wrote "Fondation Rêves d'enfants". Les Affaires (2026-11-11) wrote "Rêves d'enfants Canada".
- "Fais-Un-Vœu" is a legacy name. The latest uses we found are 2013 to 2018: newswire.ca releases from "Make-A-Wish/Fais-Un-Vœu Canada" (2018-01-23, 2018-05-15), "Fais-Un-Vœu Québec" 48 HEURES VÉLO releases (2016, 2018), and old Journal Métro stories (2013, 2014). The name also survives in stale directories (211 Québec, Grenier aux nouvelles). The name probably changed after the 2019-10-02 merger with the Children's Wish Foundation (Fondation Rêves d'enfants): https://www.newswire.ca/news-releases/children-s-wish-foundation-and-make-a-wish-r-canada-announce-merger-to-grant-more-wishes-to-children-across-canada-818029972.html
- The three "Fais-un-Vœu" protocol queries returned no in-period Canadian item that uses that name. Their other hits were French (France) charities and generic "faire un vœu" pages.

Recommendation: in `queries.json`, replace the makeawish `french_phrases` with "Rêves d'enfants Canada" (both `'` and `’`), "Make-A-Wish Rêves d'enfants", and "Fondation Rêves d'enfants", and note the change in `_changelog`. I did not edit `queries.json`. I ran these phrases as an added template (see the method notes).

## Make-A-Wish Canada: 2026-Q3 (Jul 1 to Sep 30)

1. **Community and corporate fundraisers** (12 rows, Jul to Sep). Many small local stories, for example a NAPA golf tournament, a North Bay police car wash, the Leduc tournament ($150K), Ensemble Travel ($260K), Red Sun Farms, and the Ottawa Foam Fest.
   - https://edmontonjournal.com/leduc/4th-annual-make-a-wish-tournament-raises-150000
   - https://www.travelpulse.ca/news/host/ensemble-donates-260-000-to-make-a-wish
   - https://www.baytoday.ca/local-news/nbps-hosts-car-wash-at-one-kids-place-in-north-bay-to-support-make-a-wish-12534759
2. **Pull for Wishes, Calgary** (Sep 24 event; coverage Aug 25 to Sep 28). Energy-sector teams pulled frac pumps at McMahon Stadium and raised more than $310,000. Coverage includes partner releases and the Calgary Journal.
   - https://www.sanjel.com/news/september-28-2026-pull-for-wishes-2026-raises-over-310000-for-make-a-wish-canada/
   - https://www.stepenergyservices.com/articles/pull-for-wishes-2026-raises-over-310-000-for-make-a-wish-canada-
   - https://calgaryjournal.ca/2026/09/26/calgary-pulls-together-to-grant-wish-for-child-recovering-from-critical-illness
3. **48 HEURES VÉLO / 48-Hour Ride, Quebec** (Sep 18 to 20). The 18th edition of the Mirabel cycling event drew about 2,500 riders. Most coverage is in French under the Rêves d'enfants name.
   - https://laurentides.cime.fm/nouvelles/802410/2-500-cyclistes-s-elancent-a-mirabel-pour-reves-d-enfants
   - https://mirabel.ca/actualites/26/09/22/retour-sur-les-48-h-de-velo
   - https://aeromag.ca/en/news/48-hour-ride-2026-make-a-wish
4. **Canada Post Community Foundation grant** (Sep 3). The grant funds a "Northern Lights" wish program for rural, remote, and Indigenous youth.
   - http://www.newswire.ca/news-releases/canada-post-community-foundation-announces-2026-grant-recipients-815617429.html
   - https://www.canadapost-postescanada.ca/cpc/en/our-company/news-and-media/corporate-news/news-release/2026-09-03-canada-post-community-foundation-announces-2026-grant-recipients
5. **WestJet Blue Jays wish and the Calgary Ghostbusters wish** (Jul 24 to Aug 5). These are wish-granting stories with partners.
   - https://www.westjet.com/en-ca/news/2026/a-wish-takes-flight--westjet-and-make-a-wish--canada-make-a-drea.html
   - https://calgaryherald.com/news/young-ghostbusters-fans-make-a-wish-comes-true-in-calgary
6. **HMCS Halifax Run for Wishes, Nova Scotia** (Sep 18 to 23). Navy sailors ran a relay across Nova Scotia. The record total was reported on Oct 29, in Q4.
   - https://yourquadcounties.ca/hmcs-halifax-begins-make-a-wish-relay-across-nova-scotia/
   - https://thelaker.ca/hmcs-halifax-run-for-wishes-makes-stop-in-enfield-in-support-of-make-a-wish-n-s/

Also in Q3: Yoga for Wishes in Burlington ($72,500; Jul 5 and Jul 14), the Pita Pit national campaign ($20K; Jul 28 and Aug 11), Childhood Cancer Awareness Month content (Sep 1), and Jollibee and Little Caesars partner releases.

## Make-A-Wish Canada: 2026-Q4 (Oct 1 to Dec 1)

1. **Trees of Joy / Allumez un rêve** (launched Nov 12; city events Nov 15 to Dec 1). This is the national holiday event in 12 cities: about 300 wish kids receive custom trees. It is the biggest driver of the period, with 25 verified rows including regional news in Calgary, Winnipeg, London, Grande Prairie, and Edmonton, plus syndicated copies.
   - https://makeawish.ca/news-and-media/trees-of-joy-holiday-fundraising-celebrations-return-to-12-canadian-cities-this-month-in-support-of-wish-kids
   - https://calgaryherald.com/news/make-a-wish-trees-of-joy-2026
   - https://winnipeg.citynews.ca/2026/11/23/winnipegs-make-a-wish-trees-of-joy-event-200k
   - https://www.ctvnews.ca/london/article/make-a-wish-canadas-trees-of-joy-illuminate-london-with-holiday-magic-for-local-children/
2. **Crumbl partnership** (Oct 5 launch and Nov 17 results). Crumbl sold a Make-A-Wish cookie in its Canadian stores for the month of October. The Business Wire releases were picked up widely.
   - https://www.businesswire.com/news/home/20261005532938/en/Crumbl-Partners-with-Make-A-Wish-Canada-for-Limited-Time-Campaign-Supporting-Wish-Kids
   - https://finance.yahoo.com/small-business/articles/crumbl-wish-canada-come-together-140000322.html
3. **"Wishes Are Medicine" film series** (Oct 5 to 9). New brand films with Zulu Alpha Kilo were covered in the advertising trade press.
   - https://makeawish.ca/news-and-media/make-a-wish-canada-shows-how-wishes-support-a-childs-medical-journey-with-new-series-of-films/
   - https://strategyonline.ca/2026/10/09/make-a-wish-wishes-are-medicine-2
   - http://lbbonline.com/news/make-a-wish-canada-medical-journey-ZAK?edition=europe
4. **Gingerbread Lane, Hyatt Regency Vancouver** (announced Nov 10; display Dec 3 to 28). This is a Vancouver holiday fundraiser.
   - https://www.gingerbreadlane.ca/post/vancouver-s-sweetest-holiday-tradition-returns-with-a-35-000-legacy-of-giving
   - https://www.nsnews.com/highlights/gingerbread-house-display-hyatt-vancouver-2026-13014232
5. **Dalhousie Make-A-Wish student society** (Oct 14 to 16). A former wish recipient started a campus society.
   - https://www.dal.ca/news/2026/10/14/make-a-wish-dalhousie-society.html
6. **Corporate holiday partners** (Oct 12 to Dec 1): Jollibee "Buckets of Wishes", Subaru "Share the Love", Jersey Mike's openings, and the RCMP Newfoundland and Labrador 41st Wish Trees campaign (Dec 1).
   - https://www.newswire.ca/news-releases/subaru-canada-launches-first-ever-share-the-love-event-813452599.html
   - https://rcmp.ca/en/nl/news/2026/12/4359305

## UNICEF Canada: 2026-Q3 (Jul 1 to Sep 30)

1. **Global emergency statements republished on unicef.ca** (32 rows, all brand_owned and `site_chrome_only`, so they count only in the inclusive total). These cover Sudan, Gaza, Ukraine, Haiti, mpox, cholera, and similar emergencies. They are steady background volume with no Canadian news pickup.
   - https://www.unicef.ca/en/press-release/least-330-children-killed-or-injured-sudan-during-first-six-months-2026-conflict
2. **Care Hard brand platform and the national poll** (Sep 29 to 30). A UNICEF Canada poll found Canadians want the country to show up for the world's children. It launched the "Care Hard" platform and was covered in trade press.
   - https://www.newswire.ca/news-releases/new-unicef-canada-poll-finds-canadians-want-country-to-show-up-for-the-world-s-children-amid-global-uncertainty-891009184.html
   - https://strategyonline.ca/2026/09/30/unicef-canada-care-hard
   - https://financialpost.com/press-releases/pr-newswire/new-unicef-canada-poll-finds-canadians-want-country-to-show-up-for-the-worlds-children-amid-global-uncertainty/
3. **Glow for Good Gala, Calgary, with Chef Andy Hay** (Aug 20 announcement; gala Oct 3).
   - https://www.newswire.ca/news-releases/unicef-canada-ambassador-chef-andy-hay-joining-forces-with-calgary-changemakers-to-help-drive-record-breaking-impact-for-children-871331494.html
4. **Ebola response in the DRC** (Jul 16, Aug 6): brand-owned statements.
   - https://www.unicef.ca/en/press-release/dr-congo-ebola-child-deaths-pass-300-unicef-warns-outbreak-also-threatens-essential
5. **Children's rights in sport**: Carleton's Landon Pearson Centre and UNICEF Canada (Jul 19).
   - https://carleton.ca/landonpearsoncentre/2026/landon-pearson-centre-x-unicef-canada-childrens-rights-in-sport/

## UNICEF Canada: 2026-Q4 (Oct 1 to Dec 1)

1. **National Child Day and the Youth Advocacy Program on Parliament Hill** (Nov 16 release; Nov 18 to 20 activities). This release had the widest wire pickup of the period.
   - https://www.newswire.ca/news-releases/young-canadians-have-entered-the-chat-they-want-a-say-in-the-canada-they-ll-inherit-891636928.html
   - https://financialpost.com/press-releases/pr-newswire/young-canadians-have-entered-the-chat-they-want-a-say-in-the-canada-theyll-inherit
2. **Halloween: the UNICEF box and "Scare Hard" house** (Oct 26 to Nov 5). UNICEF Canada revived the Trick-or-Treat for UNICEF orange box as a life-size Toronto house. The agency was Diamond.
   - https://www.unicef.ca/en/press-release/trick-or-treat-toronto-unicef-box-takes-over-toronto-house
   - https://strategyonline.ca/2026/10/30/unicef-scare-hard
   - https://lbbonline.com/news/diamond-transforms-toronto-home-into-giant-vintage-unicef-box-for-halloween
3. **Care Hard media push and the foreign-aid argument** (Oct 1 to Nov 13). Coverage includes a Media in Canada story, a CTV Vancouver CEO interview on falling Canadian aid, a Globe and Mail sponsored feature, and a CEO blog.
   - https://mediaincanada.com/2026/10/01/unicef-shifts-beyond-digital-with-its-biggest-media-spend-yet/
   - https://www.ctvnews.ca/vancouver/video/2026/10/05/canadian-global-aid-dropping-unicef/
   - https://www.theglobeandmail.com/life/adv/article-showing-up-for-children/
4. **Policy: Federal Budget 2026 and Bill S-212** (Oct 30, Nov 5).
   - https://www.unicef.ca/en/press-release/federal-budget-2026-unicef-canada-calls-canada-stand-children-everywhere
   - https://www.unicef.ca/en/press-release/bill-s-212-fails-advance-parliament-missed-opportunity-canadas-children-and-youth
5. **Ebola six-month mark and polio eradication** (Oct 23 to Nov 24): brand-owned statements and blogs.
   - https://www.unicef.ca/en/blog/final-mile-canadas-role-polio-eradication
6. **Global emergency statements** (19 rows, brand_owned and `site_chrome_only`; inclusive total only).

**Report Card note:** the UNICEF Canada Report Card release ("New UNICEF Report Card Shows Country Continues to Stall on Child Well-Being…") is dated 2026-05-11/12, so it falls outside both periods. A companion PDF (`/sites/default/files/2026-07/RC20_Canadian_Companion_EN.pdf`) sits in a July 2026 upload folder but has no publish date, so it is excluded. No in-period emergency appeal from UNICEF Canada itself turned up in the news results. The emergency content is global statements republished on unicef.ca.

## Method notes and problems

- **Templates.** I ran every protocol template (t1 to t6) for both brands. Templates 4 to 6 have no month term, so they are identical for both periods: I ran them once and split the results by publish date. I added templates for both brands and tagged them in `query`:
  - x1, plain short name plus Canada plus month: `"Make-A-Wish" Canada <Month> 2026` and `"UNICEF" Canada <Month> 2026`.
  - x2, plain short name plus each of 8 cities, once.
  - t7, each other exact phrase in queries.json plus 2026 (makeawish chapters; this is a no-op for UNICEF).
  - The corrected French phrases "Rêves d'enfants Canada" ('/’) and "Make-A-Wish Rêves d'enfants" under t4.

  This was 87 queries in all. UNICEF rows from x1 and x2 count only if the page has the literal "UNICEF Canada".
- **Month terms do not filter.** The search tool returns undated results, and a "July 2026" query mostly returned November items. Every period assignment therefore comes from a verified publish date: Exa page metadata, a byline in the page or snippet, or a date in the URL. It never comes from the query.
- **Capped and noisy results.** Serper rejected quoted queries ("not allowed for free accounts"), so results came from 2 or 3 providers capped at 20 per query. Volume is probably undercounted, mainly for local Make-A-Wish stories. The Jina extract credits also ran out partway through, so the remaining date checks used Exa page fetches.
- **Excluded from rows.** These were left out:
  - Social posts that the queries returned (Make-A-Wish 52 URLs, UNICEF 18 URLs: Facebook, Instagram, LinkedIn, X, Threads), because these files are news and web only.
  - Evergreen and directory pages: homepages, region and donate pages, 211 and charity directories, job posts.
  - Non-Canadian items: the US Holiday Wish Line, Make-A-Wish International, and French (France) charities.
  - Out-of-period items. Two examples: feedzop's "Keagan's Wish" (2026-12-02) and the Subaru November sales release (2026-12-02).
- **Exa dates can be update dates.** Exa dated CTV Edmonton's Trees of Joy story 2026-12-02, but the page reads "Published: December 01, 2026 at 3:25 p.m. EST", so the story is kept in Q4. Exa dated the CTV London Porsche story 09-15, but the page reads "Published: September 13", so the row uses 09-13. Treat Exa-only dates near a period boundary as approximate.
- **Not fetched.** About 62 UNICEF and 30 Make-A-Wish candidates were dropped because neither the snippet nor the title had the brand phrase, and the page text was never fetched. Most were foreign UNICEF sites, UN job boards, or generic French "rêve" or "vœu" pages. I fetched the Canadian ones in full: Winnipeg Free Press (Jul 28, UNICEF Gaza chief), Campaign Canada (Oct 2, "UNICEF urges Canadians to Care Hard"), CBC (Dec 1, World AIDS Day), World Vision Canada, UNHCR Canada, and a newswire release (Jun 30). None shows the exact phrase "UNICEF Canada" in its accessible text, or they fall outside the period, so none is counted. The Campaign Canada story is clearly about UNICEF Canada's Care Hard platform, but it is paywalled and the visible text says only "UNICEF". Count it by hand if you accept that.
- **Unverified rows.** 39 rows, mostly DonorDrive, Race Roster, and makeawish.ca event pages, are kept with `date_confidence: "unverified"` and an `event_date_hint`. The hint is the event date, not a publish date. These rows are excluded from counts.
- **Aggregators.** headtopics, feedzop, byteseu, globeverge, drimble, ratednews, newsminimalist, wisevoter, and thatericalper are tagged `outlet_type: other`. Most rewrite CTV, Postmedia, or Make-A-Wish stories and carry `syndicated_of` where the source is clear.
