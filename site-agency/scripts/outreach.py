#!/usr/bin/env python3
"""Build today's outreach batch from the tracker: one pre-filled, personalizable message per due lead.

Usage (from the agency working folder):
  outreach.py [--agency agency.json] [--file tracker.csv] [--channel email|whatsapp|all] [--limit 20] [--out outreach]

Writes outreach/<date>.md (for reviewing) and outreach/<date>.csv (to, subject, body, lead id, step).
Nothing is sent. Claude improves each message, shows the owner, then creates drafts (or sends
only when the owner approves that batch), and logs it with tracker.py.
"""
import argparse
import csv
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tracker  # noqa: E402

# Under 30 characters and specific to them. Never fake it ("Re:", "your order"): it is illegal and kills trust.
SUBJECT = "[CHECK: under 30 chars, e.g. 926 reviews, no website]"

FOOTER = """

{owner_first}
{agency}, {phone}
{address}
Not for you? Reply "no" and I won't email again."""

EMAIL = {
    1: """Hi,

[CHECK: one true line about them that only a person would notice.] But {detail}.

So I made you one: {demo_url}

The photos are placeholders, I'd swap in yours. If you want it, it's {setup}, then {monthly} a month and I look after everything.{extra}

Want me to change anything on it?""" + FOOTER,
    2: """Hi, did you get a chance to look at the site I made for {business}? {demo_url}

If something's off, tell me and I'll fix it.""" + FOOTER,
    3: """Hi, quick one about {business}: for {setup}, then {monthly} a month, the site could be live on your own domain. {demo_url}

Want me to set it up?""" + FOOTER,
    4: """Hi, last one from me. The site for {business} is still here if you want it: {demo_url}

If not, no hard feelings. All the best.""" + FOOTER,
}

WHATSAPP = {
    1: "Hi, it's {owner_first} from {agency} in {town}. I made a website for {business}: {demo_url}\nIt's yours for {setup} + {monthly}/month (hosting & updates included). If it's not for you, just say and I won't message again 🙂",
    2: "Hi again! I added [CHECK: small improvement] to your site: {demo_url}. What do you think? If it's not for you, just say and I won't message again.",
    3: "Quick one: {setup} + {monthly}/month and it's live on your own domain in a few days. Want me to set it up? If not, just say and I won't message again.",
    4: "Last message from me! The site's here if you ever want it: {demo_url}. All the best 🙂",
}


def money(ag, v):
    sym = ag.get("currency_symbol", "")
    return f"{sym}{v:g}" if isinstance(v, (int, float)) else str(v or "")


def step_for(row, why):
    if row["status"] == "site_built":
        return 1
    if why.startswith("follow-up #"):
        return int(why.split("#")[1].split()[0]) + 1
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--agency", default="agency.json")
    p.add_argument("--file")
    p.add_argument("--channel", default="email", choices=["email", "whatsapp", "all"])
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--out", default="outreach")
    p.add_argument("--today")
    a = p.parse_args()

    ag = json.load(open(a.agency, encoding="utf-8")) if os.path.exists(a.agency) else {}
    pk = (ag.get("packages") or [{}])[0]
    today = date.fromisoformat(a.today) if a.today else date.today()
    rows = tracker.load(a.file or os.environ.get("SITEAGENCY_TRACKER") or ag.get("tracker") or "tracker.csv")

    opted_out = [r for r in rows if r["status"] == "do_not_contact"]
    batch = []
    for r, why in tracker.due_items(rows, today):
        step = step_for(r, why)
        if tracker.same_contact(r, opted_out):
            print(f"Skipped #{r['id']} {r['business']}: that contact opted out under another lead.")
            continue
        if not step or not r["demo_url"] or (a.channel == "email" and step not in EMAIL):
            continue
        chans = []
        if a.channel in ("email", "all") and r["email"]:
            chans.append("email")
        if a.channel in ("whatsapp", "all") and (r["whatsapp"] or r["phone"]):
            chans.append("whatsapp")
        if not chans:
            continue
        v = {
            "name": r["contact_name"].split()[0] if r["contact_name"] else "there",
            "business": r["business"], "town": r["town"] or ag.get("city", ""),
            "demo_url": r["demo_url"], "detail": "I couldn't find a website for you",
            "owner_first": ag.get("owner_first_name", ""), "agency": ag.get("agency_name", ""),
            "phone": ag.get("phone_display", ""), "address": ag.get("postal_address", ""),
            "extra": f" {ag['extra_services_line']}" if ag.get("extra_services_line") else "",
            "setup": money(ag, pk.get("price", 300)), "monthly": money(ag, pk.get("monthly", 40)),
        }
        for ch in chans:
            if ch == "email" and step not in EMAIL:
                continue
            body = (EMAIL if ch == "email" else WHATSAPP)[step].format(**v)
            batch.append({"id": r["id"], "business": r["business"], "channel": ch, "step": step,
                          "to": r["email"] if ch == "email" else (r["whatsapp"] or r["phone"]),
                          "subject": SUBJECT.format(**v) if ch == "email" and step == 1 else ("(reply in thread)" if ch == "email" else ""),
                          "body": body})
        if len({b["id"] for b in batch}) >= a.limit:
            break

    if not batch:
        print("No outreach due today (need leads at site_built with a demo_url and contact, or follow-ups due).")
        return
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, today.isoformat())
    with open(base + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "business", "channel", "step", "to", "subject", "body"])
        w.writeheader()
        w.writerows(batch)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(f"# Outreach batch {today.isoformat()} ({len(batch)} messages)\n\nNothing has been sent. Review, then make drafts or send with the owner's OK, then log each with tracker.py.\n\n")
        for b in batch:
            label = {1: "first message", 2: "follow-up day 3", 3: "follow-up day 7", 4: "follow-up day 14"}[b["step"]]
            f.write(f"## #{b['id']} {b['business']}: {b['channel']}, {label}\n**To:** {b['to']}  \n")
            if b["subject"]:
                f.write(f"**Subject:** {b['subject']}\n")
            f.write(f"\n```\n{b['body']}\n```\n\n")
    print(f"{len(batch)} messages for {len({b['id'] for b in batch})} leads -> {base}.md / .csv")
    left = sum(b["body"].count("[CHECK") for b in batch)
    if left:
        print(f"{left} [CHECK] spots to personalize before sending.")


if __name__ == "__main__":
    main()
