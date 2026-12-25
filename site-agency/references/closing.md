# Closing the deal

## 1. The offer reply
When someone says "how much" or "I'm interested", reply the same day with:
1. Thanks + one line about what they liked
2. The package that fits them, its price, what's included, timeline
3. Payment terms (from `agency.json`, default 50% to start, 50% at launch)
4. One clear next step: "Shall I send the proposal and invoice for the deposit?"

```
Great to hear you like it! For {{BUSINESS}} I'd suggest {{PACKAGE}}: {{INCLUDES}}. It's {{PRICE}}, and it'd be live on your own domain within {{DAYS}} days of the deposit.
Payment is {{DEPOSIT_PERCENT}}% to start and the rest when it goes live. Shall I send over the details?
```

## 2. Proposal page
Copy `assets/proposal-template.html` to `sites/<slug>/proposal/index.html`, fill it, deploy. Link: `<demo-url>/proposal/`. One page: what they get, price, timeline, terms, how to accept (reply "yes" by WhatsApp/email). Keep a `noindex` meta tag on it.

## 3. Agreement
Copy `assets/agreement-template.md`, fill it, and convert to PDF or a Google Doc. Plain words, one or two pages. It's a template, **not legal advice** — tell the owner to have it checked once by a local professional if they want certainty, especially for larger jobs.

Acceptance can be as simple as the client replying "I agree" to the email with the agreement attached, plus paying the deposit. Save that reply.

## 4. Invoices
```bash
python scripts/invoice.py --client "Rosa's Bakery" --client-email rosa@example.com \
  --item "One-page website" 300 --item "Domain setup" 0 \
  --deposit 50 --due-days 7
```
- Numbers are sequential (`INV-2026-0001`, …) and stored in `invoices/counter.json`, so never reuse or skip a number — tax offices care.
- Output: `invoices/INV-2026-0001.html`. Make a PDF by opening it in a browser → Print → Save as PDF, or:
  ```bash
  node -e "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[1]);await p.pdf({path:process.argv[1].replace('.html','.pdf'),format:'A4',printBackground:true});await b.close()})()" "$PWD/invoices/INV-2026-0001.html"
  ```
- Deposit invoice first; final invoice at launch (`--deposit-paid 150` to show the amount already paid).
- Business details, tax/VAT number and payment details come from `agency.json`. If the owner is tax-registered, set `tax_rate` there.
- Record in tracker: `python scripts/tracker.py update <id> --status won --notes "INV-2026-0001 deposit sent"`.

## 5. Care plan (recurring income: the $40/month)
The monthly plan is part of the core offer, not an upsell. It covers: hosting management, small edits, keeping hours/menu up to date, a quick monthly check. Invoice monthly with `invoice.py`, or set up a recurring payment link with their payment provider (see `getting-paid.md`).

## Don'ts
- Don't start full work before the deposit (the demo is your free sample — that's enough).
- Don't promise rankings ("top of Google") or customer numbers.
- Don't hold a client's domain hostage; register it in their name.
