# Cold email outreach

Cold email works for this business because every email carries something real: a website already built for them. Keep it personal and small-batch and it reads as a favour, not spam.

## Setup (once)
1. **Sending account.** Ideally a separate address on the agency's own domain (e.g. `sam@your-agency.example` via Google Workspace or Zoho). A personal Gmail works to start, but don't risk your main inbox's reputation on volume.
2. **Domain records** (if using your own domain): set up SPF, DKIM and DMARC in the email provider's admin. It takes 10 minutes and keeps you out of spam folders.
3. **Warm up.** New address: 5–10 emails/day for the first week, ~20/day the second, then stay at 20–40 new emails/day max. Personal, one-to-one emails only. No bulk tools, no bought lists.
4. **Connect the email tool to Claude.** The Gmail connector lets Claude create drafts (and send once you approve). Any other connected mail tool works the same way.
5. **Signature** with the owner's name, agency, phone and, for US prospects, a postal address (PO box is fine).

## Who to email
Only leads whose **business email is published** for customers (on their listing, Facebook page, old website). Not personal emails of staff. Check `compliance.md` for the prospect's country: in the UK/EU, cold email to sole traders needs consent, so call or visit those first.

## The daily batch
```bash
python scripts/outreach.py --agency agency.json            # writes outreach/<date>.md + .csv
python scripts/outreach.py --agency agency.json --channel email --limit 20
```
The script picks leads that are due (first email for `site_built` leads with an email and demo URL; follow-ups on day 3/7/14) and pre-fills an email for each. Its wording is a shorter version of the templates below, with the sender's details and the opt-out line at the end. Then:

1. **Improve each email.** Read the lead's notes and listing, add one specific true detail ("saw your 4.9 rating from 127 reviews"), and keep it under ~110 words.
2. **Show the batch to the owner.** List: to, subject, first line, demo link.
3. **Owner approves** ("looks good, make the drafts" / "send them").
   - *Drafts* (default): create one Gmail draft per lead. Follow-ups go as replies in the same thread when the tool allows.
   - *Send*: only when the owner has said so for **this batch**. Send one email at a time, not BCC/mass mail. Space them out where possible.
4. **Log it:** `tracker.py contacted <id> --channel email` (first email) or `tracker.py followup <id>`.
5. **Check replies** daily (read the inbox through the connector). Draft answers using the objection playbook in `outreach.md`. Opt-outs → `tracker.py update <id> --status do_not_contact` immediately.
6. **Bounces:** mark the lead's email as bad in notes and try another channel.

## Templates

**Subject lines** (pick one, lowercase looks personal): `website for {business}` · `made this for {business}` · `{business} + a website?` · `quick one about {business}`

**First email**
```
Hi {name_or_team},

I'm {owner_first}, I build websites for local businesses around {town}.

I noticed {business} {specific_detail}, so I went ahead and built you one:
{demo_url}

If you like it, it's yours for a one-off ${setup}, then ${monthly}/month for hosting, updates and any small changes, so you never have to deal with the tech. No contracts; cancel the monthly any time.

Worth a look?

{owner_first}
{agency} · {phone}
{postal_address}

P.S. Not interested? Just reply "no thanks" and I won't email again.
```

**Day 3: reply in thread**
```
Hi again, I added {small_improvement} to your site: {demo_url}
Happy to change anything: colours, photos, wording. What do you think?
```

**Day 7**
```
Quick one: for ${setup}, then ${monthly}/month, this could be live on {suggested_domain} within a few days. Want me to set it up?
```
(Never promise a number of customers, or claim what other clients earned unless it's true and you can show it.)

**Day 14: last one**
```
I'll stop emailing after this one. The site's here if you ever want it: {demo_url}
All the best with {business}!
```

## Pricing pitch (the agency's offer)
Lead with how little it costs and how little effort it is for them:
- "**$300 one-time** to make it yours, then **$40/month** and you never think about it again: hosting, security, updates, small edits included."
- Compare to what they already spend: "less than one service call", "about the cost of a tank of gas a month".
- No contracts, cancel the monthly any time, and they own their domain.
- Keep the actual numbers in `agency.json`; the templates fill them in.

## Don'ts
- No fake "Re:" or "Fwd:" subjects, no fake urgency, no tracking pixels hidden in emails.
- Don't email the same business from multiple addresses.
- Don't keep emailing after an opt-out or after day 14.
- Don't attach files on first contact (spam filters); the demo link is enough.

## Mentioning other services
Set `extra_services_line` in `agency.json` to add one line to the first email (e.g. advertising and marketing). Word it as help ("help bringing in more customers"), never as a guaranteed increase in customers.
