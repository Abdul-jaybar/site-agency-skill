# Ratings and reviews on demo sites

Real social proof makes a demo feel like *their* site, and it's what makes a business owner stop scrolling. Do it honestly, or don't do it.

## What to collect
1. **Rating and count** (e.g. 4.9 from 127 Google reviews). This is a public fact; put it in `business.rating` and it shows in the hero, the stats strip and a badge.
2. **2–3 short reviews, 5-star (or 4-star with glowing text)**: the most specific ones ("came out on a Sunday, fixed our water heater in an hour") beat generic ones ("great service").

## How to collect them
- Use WebSearch / web fetch on the business's **public** listing pages (Google Maps listing, Yelp, Facebook reviews, Nextdoor, Checkatrade, TripAdvisor) to read the rating, count and reviews. Read pages one at a time like a person would.
- If a page can't be read (many listing sites block automated access), ask the owner to open the listing and **paste** 2–3 reviews and the rating into the chat. It takes them 30 seconds.
- Don't use scraping tools or scripts that bypass a site's blocks or terms, and don't bulk-download reviews. We only need a handful, read by hand.

## Rules
- **Word for word.** Copy the text exactly; you may shorten with "…" but never change meaning or "improve" the wording.
- **Attribute:** reviewer's first name + last initial as shown publicly (e.g. "Maria G.") and the source ("Google"). Never use full names or profile photos.
- **Never invent, combine or paraphrase reviews**, and never write "sample" reviews. If you have no real reviews, leave the `reviews` key out: the section disappears.
- Keep the rating current; if it's older than a few weeks when you send the link, re-check it.
- After the client buys, ask them to confirm they're happy showing those reviews (or switch to Google's official review widget / a link to their Google profile).
