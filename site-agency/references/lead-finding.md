# Finding leads

A good lead is a real, active local business that would clearly benefit from a website and can afford one. Quality beats volume: 10 well-chosen leads with a demo each beat 200 cold names.

## 1. Pick niches

Suggest 3–5 niches for the owner's city, with a one-line reason each. Good niches:
- Earn enough per customer that one new job pays for the site (trades, clinics, salons, builders, landscapers)
- Are found by local search ("plumber near me")
- Often run only on Facebook/Instagram/a maps listing

Rotate niches weekly so the owner learns which converts best (the tracker's `niche` column makes this visible in `summary`).

## 2. Search public listings

Use WebSearch (and any maps/directory tool available). Useful queries:
- `{{niche}} in {{town}}` and `{{niche}} near {{area}}` — look at the map pack and directories
- `{{niche}} {{town}} site:facebook.com` — Facebook-only businesses
- Local directories (Yell, Yelp, Checkatrade, Nextdoor, Google Maps listings, local chamber of commerce)

For each candidate, check:
| Signal | Good lead if… |
|---|---|
| Website | none, broken, "under construction", not mobile-friendly, or very dated |
| Activity | recent reviews/posts in the last few months (they're trading) |
| Reviews | **4.5★+ with real review counts**: a well-loved business with a bad web presence is the best pitch, and their rating makes the demo shine (see `reviews.md`) |
| Email | a published business email makes them reachable by cold email (`email-outreach.md`) |
| Contact | at least one public business contact (phone, business email, page DM) |

Skip: chains/franchises (head office decides), businesses that look closed, anyone with a modern site already.

### Website check: do this for every lead before building anything
**Google Maps is the source of truth.** The method: search the business name, look at the Google Maps panel, and if there is a **Website** button, click it. If it opens a page about *this* business (even a page on a template or directory host like `some-directory.example/<town>/<business>`), they already have a website, so skip them. Only a lead with **no Website button** (or a button that only goes to Facebook/Instagram/a booking page) is a "no website" lead.

Checking by hand takes seconds and is the default. For a small hand-picked list, `scripts/maps_check.js` (Playwright, headless Chromium) does the same look-up:
```bash
node scripts/maps_check.js leads.csv maps-check.csv   # needs columns: #, business, address, phone
```
It writes website / Google rating / review count / status (`HAS WEBSITE`, `social/booking only`, `no website`, `no storefront`, `not found`, `closed`) per lead and carries on where it stopped. It does 25 leads a run at most: Google's terms bar mass downloads and bulk feeds of Maps content, so don't raise the limit, run copies side by side or build a database from it. If Google blocks it, check by hand. `no storefront` means Google shows no address, so it is usually run from home: skip it. An address can still be someone's house, so check unit-less residential streets by eye. Build only for `no website` and `social/booking only` rows, best rating and review count first. Treat `not found` as "check by hand".

If the script can't run, fall back to the manual checks below. Directory and booking pages (Fresha, Booksy, Yelp, Poyst…) rarely link to the business's own site, so "no website in the results" proves nothing. For each lead:
1. Search the plain name + town **with directories excluded** (e.g. WebSearch with `blocked_domains` = fresha.com, booksy.com, poyst.com, yelp.*, yellowpages.*, birdeye.com) and look for a domain that matches the business name.
2. Also try the obvious domains directly: `<name>.ca` / `.com` (e.g. `curl -sI https://rosasbakery.example`).
3. Check the Facebook/Instagram/Google listing for a website link.
4. If a site exists, screenshot it on phone and desktop. Only keep the lead if it's clearly weak (broken, not mobile-friendly, very dated, no booking/phone, "under construction") and note exactly what's wrong. The pitch becomes a **redesign**, not "you have no website".
5. Ask the owner to confirm "no website" on Google Maps before you build. It takes them seconds.

## 3. Present a shortlist

Show a table: business, niche, area, what's wrong with their web presence, public contact found, source link. Ask the owner to confirm each one and add any contact details they know. **You can't verify everything** — listings go stale — so the owner checks before outreach.

Only collect **business** contact details that the business has published for customers to use. Don't hunt for personal phone numbers or personal social profiles of owners/staff.

## 4. Add to the tracker

```bash
python scripts/tracker.py add --business "Rosa's Bakery" --niche bakery --town Leeds \
  --phone "+44 113 496 0000" --email "" --instagram "@rosasbakery" \
  --source "https://maps.google.com/..." --notes "Facebook only, 4.7★ 85 reviews"
```

## Bring-your-own leads
If the owner pastes a list or CSV, map its columns to the tracker fields and add each row. Ask before importing more than ~50 at once — big lists usually mean low-quality leads.

## Email-first leads

`scripts/overture_leads.py` pulls every business in an area that publishes an email but lists no website, from Overture Maps open data. Then:
1. Check each one for a website as above. Many turn out to have one.
2. **Confirm the email on the business's own public page** (site, Facebook page, listing) with no "no solicitation" note. Open data is not consent, and in some countries you need consent first: `compliance.md`.
3. Require 4.3+ stars and 25+ reviews. Google often hides the count when signed out, so read it from the business's public Fresha, Birdeye, Wanderlog or Tripadvisor page. No count found: skip.
4. Check the name, address and phone match across sources before building.
5. Send in small daily batches (20 to 30), each written for that business and approved by the owner. Bulk identical mail is spam, and gets the owner's mailbox blocked.
