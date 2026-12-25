#!/usr/bin/env python3
"""SiteAgency lead tracker — a plain CSV you can also open in Excel/Sheets.

Usage (run from your agency working folder):
  tracker.py add --business "Rosa's Bakery" --niche bakery --town Leeds [--phone ..] [--email ..] ...
  tracker.py update <id> [--status site_built] [--demo-url URL] [--notes "..."] [--next-action 2027-01-15] ...
  tracker.py contacted <id> --channel whatsapp     # first message sent (sets dates)
  tracker.py followup <id>                         # a follow-up was sent
  tracker.py due                                   # what needs doing today
  tracker.py list [--status contacted] [--niche bakery]
  tracker.py show <id>
  tracker.py summary

Tracker file: --file PATH, else $SITEAGENCY_TRACKER, else ./tracker.csv (created on first add).
Dates are YYYY-MM-DD. --today YYYY-MM-DD overrides today's date (for testing).
"""
import argparse
import csv
import os
import re
import sys
from datetime import date, timedelta

FIELDS = [
    "id", "business", "niche", "town", "contact_name", "phone", "email", "whatsapp",
    "instagram", "facebook", "source", "demo_url", "status", "channel",
    "first_contact", "last_contact", "followups", "next_action", "notes", "created",
]
STATUSES = ["new", "site_built", "contacted", "replied", "negotiating", "won", "lost",
            "cold", "do_not_contact"]
FOLLOWUP_DAYS = [3, 7, 14]  # days after first contact
COLD_AFTER_LAST = 7          # days after the day-14 follow-up with no reply -> suggest cold


def tracker_path(args):
    return args.file or os.environ.get("SITEAGENCY_TRACKER") or "tracker.csv"


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in FIELDS:
            r.setdefault(k, "")
    return rows


def save(path, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def parse_date(s):
    try:
        return date.fromisoformat(s) if s else None
    except ValueError:
        return None


def find(rows, rid):
    for r in rows:
        if r["id"] == str(rid):
            return r
    sys.exit(f"No lead with id {rid}. Run `tracker.py list` to see ids.")


def same_contact(row, others):
    """The first lead in others that shares row's email or phone number, or None."""
    def keys(r):
        phones = {re.sub(r"\D", "", r.get(k) or "")[-10:] for k in ("phone", "whatsapp")}
        return {(r.get("email") or "").strip().lower()} | phones
    mine = keys(row) - {""}
    return next((o for o in others if o["id"] != row["id"] and mine & keys(o)), None)


def refuse_opted_out(r):
    if r["status"] == "do_not_contact":
        sys.exit(f"#{r['id']} {r['business']} asked not to be contacted. Not updating.")


def today_of(args):
    return date.fromisoformat(args.today) if args.today else date.today()


EDITABLE = ["business", "niche", "town", "contact_name", "phone", "email", "whatsapp",
            "instagram", "facebook", "source", "demo_url", "status", "channel",
            "next_action", "notes"]


def add_field_args(p, required_business=False):
    for name in EDITABLE:
        flag = "--" + name.replace("_", "-")
        if name == "business" and required_business:
            p.add_argument(flag, required=True)
        elif name == "status":
            p.add_argument(flag, choices=STATUSES)
        else:
            p.add_argument(flag)


def cmd_add(args):
    path = tracker_path(args)
    rows = load(path)
    dup = [r for r in rows if r["business"].strip().lower() == args.business.strip().lower()
           and r["town"].strip().lower() == (args.town or "").strip().lower()]
    if dup and not args.force:
        sys.exit(f"Already tracked as id {dup[0]['id']} ({dup[0]['status']}). Use --force to add anyway.")
    new_id = str(max([int(r["id"]) for r in rows if r["id"].isdigit()] + [0]) + 1)
    row = {k: "" for k in FIELDS}
    for name in EDITABLE:
        v = getattr(args, name, None)
        if v is not None:
            row[name] = v
    row.update(id=new_id, status=row["status"] or "new", followups="0",
               created=today_of(args).isoformat())
    out = same_contact(row, [r for r in rows if r["status"] == "do_not_contact"])
    if out:
        sys.exit(f"Not added: #{out['id']} {out['business']} has the same contact details and asked not to be contacted.")
    rows.append(row)
    save(path, rows)
    print(f"Added #{new_id}: {row['business']} ({row['niche'] or 'no niche'}, {row['town'] or 'no town'}) -> {path}")


def cmd_update(args):
    path = tracker_path(args)
    rows = load(path)
    r = find(rows, args.id)
    if args.status and args.status != "do_not_contact":
        refuse_opted_out(r)
    changed = []
    for name in EDITABLE:
        v = getattr(args, name, None)
        if v is None:
            continue
        if name == "notes" and r["notes"] and not args.replace_notes:
            v = f"{r['notes']} | {today_of(args).isoformat()}: {v}"
        r[name] = v
        changed.append(name)
    if args.demo_url and r["status"] == "new" and not args.status:
        r["status"] = "site_built"
        changed.append("status")
    save(path, rows)
    print(f"Updated #{r['id']} {r['business']}: {', '.join(changed) or 'nothing'} (status={r['status']})")


def cmd_contacted(args):
    path = tracker_path(args)
    rows = load(path)
    r = find(rows, args.id)
    refuse_opted_out(r)
    t = today_of(args).isoformat()
    r["first_contact"] = r["first_contact"] or t
    r["last_contact"] = t
    if args.channel:
        r["channel"] = (r["channel"] + "," + args.channel).strip(",") if r["channel"] and args.channel not in r["channel"] else (r["channel"] or args.channel)
    if r["status"] in ("new", "site_built", ""):
        r["status"] = "contacted"
    save(path, rows)
    print(f"#{r['id']} {r['business']} contacted on {t} via {r['channel'] or '?'}. Follow-ups due on day 3, 7, 14.")


def cmd_followup(args):
    path = tracker_path(args)
    rows = load(path)
    r = find(rows, args.id)
    refuse_opted_out(r)
    r["followups"] = str(int(r["followups"] or 0) + 1)
    r["last_contact"] = today_of(args).isoformat()
    save(path, rows)
    print(f"#{r['id']} {r['business']}: follow-up {r['followups']} logged.")


def due_items(rows, today):
    items = []
    for r in rows:
        s = r["status"]
        na = parse_date(r["next_action"])
        if s in ("do_not_contact", "won", "lost"):
            if na and na <= today and s == "won":
                items.append((r, "check-in (next_action date reached)"))
            continue
        if na and na <= today:
            items.append((r, f"next action was set for {na.isoformat()}"))
            continue
        if s == "new":
            items.append((r, "build demo site"))
        elif s == "site_built":
            items.append((r, "write & send first message"))
        elif s == "contacted":
            first = parse_date(r["first_contact"])
            if not first:
                continue
            n = int(r["followups"] or 0)
            age = (today - first).days
            if n < len(FOLLOWUP_DAYS) and age >= FOLLOWUP_DAYS[n]:
                items.append((r, f"follow-up #{n + 1} (day {FOLLOWUP_DAYS[n]}, now day {age})"))
            elif n >= len(FOLLOWUP_DAYS):
                last = parse_date(r["last_contact"]) or first
                if (today - last).days >= COLD_AFTER_LAST:
                    items.append((r, "no reply after 3 follow-ups -> mark cold"))
        elif s in ("replied", "negotiating"):
            last = parse_date(r["last_contact"])
            if not last or (today - last).days >= 2:
                items.append((r, f"{s}: reply waiting on you"))
    return items


def fmt_row(r):
    bits = [f"#{r['id']}", r["business"]]
    if r["town"]:
        bits.append(f"({r['town']})")
    return " ".join(bits)


def cmd_due(args):
    rows = load(tracker_path(args))
    today = today_of(args)
    items = due_items(rows, today)
    if not items:
        print(f"Nothing due on {today.isoformat()}. Find new leads or build more demos.")
        return
    print(f"Due on {today.isoformat()} ({len(items)}):")
    for r, why in items:
        contact = r["phone"] or r["whatsapp"] or r["email"] or r["instagram"] or r["facebook"] or "no contact yet"
        print(f"  - {fmt_row(r)}: {why} [{r['status']}] {contact}" + (f" {r['demo_url']}" if r["demo_url"] else ""))


def cmd_list(args):
    rows = load(tracker_path(args))
    if args.status:
        rows = [r for r in rows if r["status"] == args.status]
    if args.niche:
        rows = [r for r in rows if r["niche"].lower() == args.niche.lower()]
    if not rows:
        print("No leads match.")
        return
    for r in rows:
        print(f"  {fmt_row(r):40} {r['status']:15} {r['niche']:14} {r['demo_url']}")


def cmd_show(args):
    r = find(load(tracker_path(args)), args.id)
    for k in FIELDS:
        if r[k]:
            print(f"{k:14} {r[k]}")


def cmd_summary(args):
    rows = load(tracker_path(args))
    if not rows:
        print("Tracker is empty. Add your first lead with `tracker.py add`.")
        return
    counts = {s: 0 for s in STATUSES}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"Pipeline ({len(rows)} leads):")
    for s in STATUSES:
        if counts.get(s):
            print(f"  {s:15} {counts[s]}")
    niches = {}
    for r in rows:
        n = r["niche"] or "(none)"
        d = niches.setdefault(n, {"total": 0, "contacted": 0, "replied": 0, "won": 0})
        d["total"] += 1
        if r["first_contact"]:
            d["contacted"] += 1
        if r["status"] in ("replied", "negotiating", "won", "lost"):
            d["replied"] += 1
        if r["status"] == "won":
            d["won"] += 1
    print("By niche (contacted -> replied -> won):")
    for n, d in sorted(niches.items(), key=lambda x: -x[1]["total"]):
        print(f"  {n:15} {d['total']} leads, {d['contacted']} contacted, {d['replied']} replied, {d['won']} won")
    print(f"Due today: {len(due_items(rows, today_of(args)))} (run `tracker.py due`)")


def main():
    p = argparse.ArgumentParser(description="SiteAgency lead tracker")
    p.add_argument("--file")
    p.add_argument("--today", help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add"); add_field_args(a, required_business=True)
    a.add_argument("--force", action="store_true")
    a.set_defaults(fn=cmd_add)

    u = sub.add_parser("update"); u.add_argument("id"); add_field_args(u)
    u.add_argument("--replace-notes", action="store_true")
    u.set_defaults(fn=cmd_update)

    c = sub.add_parser("contacted"); c.add_argument("id"); c.add_argument("--channel")
    c.set_defaults(fn=cmd_contacted)

    f = sub.add_parser("followup"); f.add_argument("id"); f.set_defaults(fn=cmd_followup)
    sub.add_parser("due").set_defaults(fn=cmd_due)
    l = sub.add_parser("list"); l.add_argument("--status", choices=STATUSES); l.add_argument("--niche")
    l.set_defaults(fn=cmd_list)
    s = sub.add_parser("show"); s.add_argument("id"); s.set_defaults(fn=cmd_show)
    sub.add_parser("summary").set_defaults(fn=cmd_summary)

    # allow global flags after the subcommand too
    argv = sys.argv[1:]
    for flag in ("--file", "--today"):
        if flag in argv:
            i = argv.index(flag)
            if i > 0 and i + 1 < len(argv):
                argv = [flag, argv[i + 1]] + argv[:i] + argv[i + 2:]
    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
