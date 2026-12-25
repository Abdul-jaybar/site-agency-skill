# SiteAgency

**A Claude skill that helps you run a one-person web agency for local businesses.** It finds shops and trades with no website, builds each one a demo site, drafts your emails and follow-ups, keeps track of every lead, and prepares the proposal, agreement and invoice when someone says yes.

You stay in charge: Claude drafts, and nothing is sent until you approve it.

Made by **Abdullah Noaman**, built with Claude. Free and open source under the MIT License.

| Plumber, `bold` style | Café, `warm` style | Barber, `luxe` style |
|---|---|---|
| [![Demo site for a plumber](docs/plumber.jpg)](https://siteagency-demos.vercel.app/plumber/) | [![Demo site for a café](docs/cafe.jpg)](https://siteagency-demos.vercel.app/cafe/) | [![Demo site for a barber](docs/barber.jpg)](https://siteagency-demos.vercel.app/barber/) |

[Open the three demo sites](https://siteagency-demos.vercel.app). The businesses, ratings, prices and phone numbers in them are made up.

## What it does

1. **Finds leads.** Looks through public listings for well-reviewed businesses with no website, and shows you a shortlist to confirm.
2. **Builds a demo site.** One content file becomes a finished one-page site for phone and desktop. There are 6 design styles, a photo library sorted by trade, and a "make it yours" form at the bottom.
3. **Drafts the outreach.** A short first email, then follow-ups on day 3, 7 and 14, plus WhatsApp, text, phone and DM scripts and replies to common objections.
4. **Tracks everything.** A plain CSV file knows who is due today, who replied and who asked to be left alone.
5. **Closes the deal.** A proposal page, a plain-words agreement and numbered invoices.

## Install

### Claude on the web or desktop

1. Download [`dist/site-agency.zip`](dist/site-agency.zip). Don't unzip it.
2. In Claude, turn on **Settings > Capabilities > Create and edit files**.
3. Click **Plugins** in the sidebar, then **Add > Upload plugin**, and pick the zip. If your sidebar says **Customize** instead, go to **Customize > Skills > + > Create skill > Upload a skill**.
4. Make sure **site-agency** is switched on in your skills list.

`dist/site-agency.skill` is the same file under the other name some Claude apps use for skills.

### Claude Code

```bash
git clone https://github.com/Abdul-jaybar/site-agency-skill.git
mkdir -p ~/.claude/skills
cp -r site-agency-skill/site-agency ~/.claude/skills/
```

## First chat

Say **"Set up my web agency."** Claude asks for your agency name, contact details, country, currency and prices, and saves them in a file called `agency.json`. Then try:

- "Find 10 plumbers and electricians in Leeds with no website."
- "Build a demo site for lead 3."
- "Draft today's emails."
- "What's due today?"
- "Rosa said yes. Make the proposal, agreement and deposit invoice."

To put demos online you need somewhere to host them. The skill has steps for GitHub and Vercel. Vercel's free plan is for non-commercial use only, so use a paid plan or another host that allows business use. Connecting Gmail to Claude is optional and lets it save your emails as drafts.

## The rules it follows

These are built into the skill. Please keep them in if you change it.

- **You approve every send.** One email at a time, never a mass blast or a bought list.
- **A no is final.** First messages carry an opt-out. Anyone who opts out is marked `do_not_contact`, and the tracker refuses to log them as contacted again or add the same phone or email twice.
- **Nothing is made up.** Ratings, reviews, hours and prices come from a public source or from you. Anything unsure is marked `[CHECK]`.
- **Photos are honest.** Demos use free stock photos labelled as samples. A business's own photos go in only with its permission.
- **No promises** about Google rankings, sales or income, to them or to you.

**The law is on you.** Rules on cold emails, texts and calls differ by country, and some need consent first. Read [`compliance.md`](site-agency/references/compliance.md) before your first campaign. Nothing here is legal or tax advice, and results aren't guaranteed.

## Prices

The skill starts at $300 to set up a site and $40 a month for hosting and small edits. Change both, along with your currency, in `agency.json`.

## Use the scripts without Claude

They need Python 3 and nothing else. From this folder:

```bash
# List the design styles, then build a demo site
python3 site-agency/scripts/build_site.py --styles
python3 site-agency/scripts/build_site.py examples/plumber.json --agency examples/agency.json --out sites/test/index.html

# Add a lead, link its demo and see what's due
python3 site-agency/scripts/tracker.py add --business "Rosa's Bakery" --niche bakery --town Leeds --email rosa@example.com
python3 site-agency/scripts/tracker.py update 1 --demo-url https://example.com/rosas-bakery
python3 site-agency/scripts/tracker.py due

# Draft today's messages (this sends nothing)
python3 site-agency/scripts/outreach.py --agency examples/agency.json

# Make a deposit invoice
python3 site-agency/scripts/invoice.py --agency examples/agency.json --client "Rosa's Bakery" --item "One-page website" 300 --deposit 50
```

Two optional lead scripts need more: `overture_leads.py` needs `pip install duckdb`, and `maps_check.js` needs Node and Playwright. Google limits what you can collect from Maps, so `maps_check.js` stops at 25 businesses a run and checking by hand is the default.

## What's in here

| Folder | What it holds |
|---|---|
| `site-agency/` | The skill: instructions, guides, templates and scripts |
| `dist/` | The same skill, packaged to upload |
| `examples/` | Three made-up businesses and the sites built from them |

If you change the skill, package it again with:

```bash
zip -FSrX dist/site-agency.zip site-agency -x "*__pycache__*"
cp dist/site-agency.zip dist/site-agency.skill
```

**Keep your own data private.** Your `agency.json`, lead lists, tracker and invoices hold personal details. The `.gitignore` leaves them out, so don't force them in, and keep your agency's own repository private.

## License

[MIT](LICENSE). The icons, photos and fonts belong to others and have their own terms, listed in [THIRD-PARTY-NOTICES.md](site-agency/THIRD-PARTY-NOTICES.md).
