# Outreach: first messages, follow-ups, objections

For **email** (the main channel), use `email-outreach.md` and `scripts/outreach.py`. This file covers the other channels and replies.

## Principles
- **Lead with the thing you made, not with yourself.** "I made a website for Rosa's Bakery — here it is" beats "I'm a web designer offering services".
- **Short.** Phone-screen length. One link. One question.
- **Specific.** Mention one true detail (their reviews, their area, their Facebook-only presence).
- **No pressure, easy out.** Every message has a polite way to say no or opt out. People reply more when they don't feel trapped — and in many countries it's the law.
- **Owner's voice.** Use their first name and agency name from `agency.json`. Match their tone; default warm and plain.
- **Never** fake familiarity ("as we discussed"), fake urgency ("only today"), or fake scarcity.

Fill `{{...}}` from the tracker and `agency.json`. Present each message in its own code block so it's easy to copy.

## First message by channel

### Email
Subject options: `A website for {{BUSINESS}}` / `Made this for {{BUSINESS}}`
```
Hi {{CONTACT_NAME or "there"}},

I'm {{OWNER_FIRST_NAME}}, I build websites for local businesses in {{TOWN}}.

I noticed {{BUSINESS}} {{TRUE_DETAIL e.g. "has great reviews but no website"}}, so I made you a preview of what one could look like:

{{DEMO_URL}}

If you like it, it's yours for a one-off {{SETUP_PRICE}}, then {{MONTHLY_PRICE}}/month for hosting and updates. No contracts. If it's not for you, no problem at all.

{{OWNER_FIRST_NAME}}
{{AGENCY_NAME}} · {{OWNER_PHONE}}
{{POSTAL_ADDRESS if required by law in their country}}

Not interested? Just reply "no thanks" and I won't contact you again.
```

### WhatsApp / SMS
```
Hi, it's {{OWNER_FIRST_NAME}} from {{AGENCY_NAME}} in {{TOWN}}. I made a free preview website for {{BUSINESS}}: {{DEMO_URL}}
Happy to make it yours if you like it. If not, just say and I won't message again 🙂
```
(SMS: drop the emoji, keep under 300 characters, include opt-out wording like "Reply STOP to opt out" where required.)

### Instagram / Facebook DM
```
Hi {{BUSINESS}} 👋 Love your {{TRUE_DETAIL e.g. "cakes"}}! I build sites for local businesses and made you a quick preview: {{DEMO_URL}}
Would you want something like this? No worries if not.
```

### Call script (30–60 seconds)
```
Hi, is that {{BUSINESS}}? … My name's {{OWNER_FIRST_NAME}}, I'm a local web designer in {{TOWN}}. Have you got one minute?
[If no → "No problem, can I text you a link instead?" → end]
I noticed you don't have a website, so I actually built a preview for you — it's already live with your name and number on it. Could I text you the link so you can have a look when you're free?
[Yes → get the best number/WhatsApp → send → "I'll check in in a few days."]
[Already have one / not interested → "Totally understand, thanks for your time." → mark in tracker]
```
Call during quiet hours for the trade (not lunch rush for cafés, not 8am for trades on the way to jobs).

## Follow-ups (day 3, 7, 14)

Each follow-up adds something new and gets shorter. Reply in the same thread/channel.

**Day 3 — add value**
```
Hi again — I added {{SMALL_IMPROVEMENT e.g. "your opening hours and a click-to-call button"}} to your preview: {{DEMO_URL}}. What do you think?
```
**Day 7 — make it concrete**
```
Quick one: the site would cost {{STARTER_PRICE}} and could be live on your own domain within {{DAYS}} days. Want me to set it up?
```
**Day 14 — close the loop**
```
Last message from me. The preview for {{BUSINESS}} is still here if you ever want it: {{DEMO_URL}}. All the best!
```
After day 14 → `status=cold`. Take the demo down after a few months, or straight away if they ask.

## Objection replies

| They say | Reply (adapt) |
|---|---|
| "How much?" | "$300 one-time to make it yours, then $40/month: hosting, security, updates and small edits included, no contract." Then: "Want me to put it on your own domain this week?" |
| "Too expensive" | "Totally fair. For context it's less than one service call, and the $40 covers everything so there are no surprise bills. What would feel right?" Offer to split the $300 into two payments. Don't drop the monthly. |
| "I get enough work from Facebook / word of mouth" | "That's great — the site just catches the people who Google you after hearing about you. It works alongside your Facebook, and I link the two." |
| "I already have someone / my nephew is doing one" | "Good to hear! Feel free to show them the preview for ideas. If anything changes, I'm here." → mark `cold`, no push. |
| "Is this a scam? Why is it free?" | "Fair question! The preview is free so you can see it before deciding — you only pay if you want it on your own domain. Here's my number: {{PHONE}}, happy to chat." |
| "Send me more info" | Send the proposal page link (`closing.md`) — one page, prices, what happens next. |
| "Not now / maybe later" | "No problem — shall I check back in {{MONTH}}?" → set `next_action` date in the tracker. |
| "Stop / not interested / unsubscribe" | "Sorry to bother you, I won't contact you again." → `status=do_not_contact`. Never draft for them again. |
| Wants changes | Make them, redeploy same link, reply "Done — same link." Two rounds of free changes before they commit is a good limit. |

## Logging
After the owner confirms a message went out:
```bash
python scripts/tracker.py contacted <id> --channel whatsapp
```
After a reply:
```bash
python scripts/tracker.py update <id> --status replied --notes "asked for price"
```
