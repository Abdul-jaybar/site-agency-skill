# Building a demo site

The demo is the pitch. A business owner who sees their own name, their trade, their town, their real rating and great photos on a fast, polished page understands the offer in five seconds. Generic-looking sites get ignored, so quality is the whole game.

**Never hand-write a site from scratch.** Use the generator: it guarantees a professional layout, typography, icons, animations, mobile call bar, map and claim section every time. Your job is the *content* and the *photo choices*.

## 1. Pick a style

```bash
python scripts/build_site.py --styles
```

| Style | For | Look |
|---|---|---|
| `bold` | plumber, electrician, locksmith, HVAC, pest control, towing | full-screen photo hero, heavy sans headings, orange accent, floating "call now" card |
| `earth` | builder, roofer, landscaper, carpenter, kitchen fitter, painter | full-screen photo hero, condensed uppercase headings, forest green |
| `warm` | café, bakery, restaurant, takeaway, food truck, bar | split hero with big rounded photo, serif headings, cream and terracotta |
| `luxe` | barber, hair/beauty salon, nails, spa, tattoo | dark, elegant serif, gold accent, full-screen photo hero |
| `calm` | dentist, physio, clinic, therapist, accountant, solicitor, tutor | split hero, clean white and teal |
| `fresh` | cleaner, pet groomer, florist, retail, car wash, phone repair, gym | split hero, bright blue, rounded |

Override the accent to match the business's sign/logo/van: `"colors": {"accent": "#d62828"}` (keep text readable: dark accents need `"accent_ink": "#ffffff"`).

## 2. Write the content file

Copy `assets/site.example.json` to `sites/<slug>.json` and replace everything. Every section is optional: delete a key and that section disappears. Available keys:

- `business`: name, trade, town, areas[], phone, whatsapp (digits, international), email, address, hours [[days, times]], rating {score, count, source}
- `hero`: eyebrow, headline, sub, image, card_label, cta_primary/cta_secondary {label, href, icon}
- `highlights[]` (3 short true selling points), `stats[]` {value, label}
- `services[]` {title, text, image or icon, price}, `services_meta` {kicker, title, sub}
- `about` {kicker, heading, text[], points[], image}
- `steps[]` {title, text}
- `gallery[]` (3–7 photos), `gallery_meta`
- `reviews[]` {text, name, source, stars}: `stars` is 5 unless you set it, so set it for a 4-star review; real reviews only, see `reviews.md`
- `faq[]` {q, a}, `cta` {heading, text, button}

Icons available: phone chat mail check star clock pin arrow droplet zap wrench flame home shield sparkles scissors coffee utensils leaf hammer truck heart calendar brush car smile dumbbell users tag thermometer key paw flower.

### Copy that sells
- **Headline = the customer's problem solved, in their words.** "Leaks, clogs & water heaters, fixed today." beats "Welcome to Harbor Lane Plumbing".
- Sub-line: who you are + why trust you, one sentence.
- Name the town and areas (good for people and for Google).
- Short sentences. Local voice. No buzzwords ("solutions", "synergy", "world-class").
- **Only true facts.** Ratings/review counts from the public listing; services and prices only if publicly listed. Unsure? Leave it out or write `[CHECK: …]`. The build prints any `[CHECK]` left.
- Never invent: years in business, licences, awards, guarantees, response times, staff names. ("Same-day visits" only if the business says so publicly.)

## 3. Choose photos

Use `assets/photo-library.json` (free Unsplash photos, sorted by trade). Write them as `"unsplash:<id>"`.
- **Hero:** pick an entry marked `"hero": true`: moody, wide, with space for text.
- **Services:** one photo per service that literally shows the service.
- **Gallery:** 3, 5 or 7 photos; don't reuse the hero.
- Don't repeat a photo on the same page if you can avoid it.
- If the business has its own good photos publicly on its website/Instagram/Facebook, **don't copy them into the demo** (they may not own the rights, and it looks like we took them). Use library photos; the client sends their own after buying.
- Any other free-licence photo URL also works (Unsplash/Pexels). If you add a new Unsplash id, check it loads and shows the right thing before using it.

## 4. Build

```bash
python scripts/build_site.py sites/<slug>.json --agency agency.json --out sites/<slug>/index.html
```

## 5. Design review loop (don't skip this)

Screenshot and look at it. If Playwright is available:

```bash
node -e "
const{chromium}=require('playwright');(async()=>{const f=process.argv[1];const b=await chromium.launch(process.env.HTTPS_PROXY?{proxy:{server:process.env.HTTPS_PROXY}}:{});
for(const[w,h,n]of[[390,844,'phone'],[1440,900,'desktop']]){const p=await b.newPage({viewport:{width:w,height:h}});
await p.goto('file://'+f,{waitUntil:'networkidle'});await p.evaluate(()=>document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in')));
await p.waitForTimeout(1500);await p.screenshot({path:f.replace('index.html',n+'.png'),fullPage:true});}await b.close()})()" "$PWD/sites/<slug>/index.html"
```

Score it honestly, fix, rebuild, repeat (max 3 rounds):
1. **3-second test:** on the phone screenshot, can you tell what they do, where, and how to call, without scrolling?
2. **Photos:** does every photo match its caption/service? Is the hero striking, with readable text over it?
3. **Headline:** under ~8 words, about the customer's problem?
4. **No gaps:** no empty sections, orphan cards or odd gallery holes?
5. **Facts:** phone, name, town correct; no `[CHECK]` left; nothing invented?
6. **Would the owner be proud to send this link to their customers?** If not, what one change would fix that?

Delete the PNGs before deploying.

## 6. Deploy
See `hosting.md`. Record the live URL: `python scripts/tracker.py update <id> --demo-url <url>`.

## After they buy
Set `"demo": false` (removes the preview ribbon, claim section and noindex tag), swap in their photos (put files next to `index.html` and reference them as `"photos/front.jpg"`), add real reviews they approve, rebuild, redeploy, connect their domain.

## Add what the business needs
| Business | Add |
|---|---|
| Salons, barbers, spas, groomers | booking: if they have a booking page, point `hero.cta_primary` and `cta.href` at it; if not, add `request` |
| Restaurants, cafes, bakeries | `prices` as the menu |
| Contractors, movers, cleaners | `request` with `"ask_date": false`, title "Get a quote" |

- `prices`: {kicker, title, note, groups: [{name, items: [{name, price, text}]}]}. Real prices only.
- `request`: {kicker, title, text, button, options: [...], options_label, ask_date}. Opens the visitor's email app (or text app if there is no business email) with the request filled in. It does not check availability or confirm a slot, so call it a request, never "instant booking". On a demo it sends nothing. For true online booking, the business needs its own booking account (Square, Fresha, etc.); link to it once they have one.


## Match the colours to the customer

Pick the style and accent for the people who use the business, and for the colours already on its sign or logo:
- Nails, hair, lashes, beauty, cakes, boutiques: light and soft (`fresh`, `calm`) with rose, blush, lilac or sage. Not black and gold, unless their own branding is.
- Barbers, tattoo, gyms: dark or bold (`luxe`, `bold`).
- Restaurants and cafes: `warm` or `earth`, accent taken from their sign.
- Trades: `bold`; clinics, daycares: `calm`.

## Their own photos

Only once the business has said yes: ask in the first reply, or use what they send after buying. Save the files in `<slug>/photos/`. Being public on Facebook or Instagram isn't permission. Never use customers' photos from Google or Tripadvisor (the customer owns them) or photos where strangers are recognisable. Until then the demo uses library photos, and the email says they are placeholders.

## Final check before sending

- Screenshot the **whole** page, phone and desktop, and look at the bottom too (pitch, price, contact).
- The hero photo must show what the business sells. No match? Pick another library photo or a style without a photo hero.
- Only list dishes, services and hours you found in a source. If sources disagree on hours, leave hours out.
- Re-check the rating and review count the day you send. Quotes must be word for word.
- Food businesses: set `business.services_label` to `"Menu"`.
