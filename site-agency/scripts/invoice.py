#!/usr/bin/env python3
"""SiteAgency invoices — sequential numbers, clean printable HTML.

Usage (run from your agency working folder, which holds agency.json):
  invoice.py --client "Rosa's Bakery" [--client-email ..] [--client-address ..] \
             --item "One-page website" 300 [--item "Domain setup" 15] \
             [--deposit 50] [--deposit-paid 150] [--due-days 7] [--note "..."]

  --deposit N        bill N% of the total now (deposit invoice)
  --deposit-paid X   amount already received; shown and subtracted (final invoice)
  --dry-run          print the next number and totals without saving anything

Writes invoices/INV-<year>-<nnnn>.html and keeps the counter in invoices/counter.json.
Business details, currency, tax and payment methods come from agency.json (--agency PATH).
"""
import argparse
import html
import json
import os
import sys
from datetime import date, timedelta


def money(amount, symbol):
    return f"{symbol}{amount:,.2f}"


def load_agency(path):
    if not os.path.exists(path):
        sys.exit(f"{path} not found. Copy assets/agency.example.json to agency.json and fill it in.")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def next_number(folder, year, dry):
    counter_path = os.path.join(folder, "counter.json")
    data = {}
    if os.path.exists(counter_path):
        with open(counter_path, encoding="utf-8") as f:
            data = json.load(f)
    n = int(data.get(str(year), 0)) + 1
    if not dry:
        os.makedirs(folder, exist_ok=True)
        data[str(year)] = n
        with open(counter_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    return f"INV-{year}-{n:04d}"


def main():
    p = argparse.ArgumentParser(description="Create a numbered invoice")
    p.add_argument("--agency", default="agency.json")
    p.add_argument("--out", default="invoices")
    p.add_argument("--client", required=True)
    p.add_argument("--client-email", default="")
    p.add_argument("--client-address", default="")
    p.add_argument("--item", nargs=2, action="append", metavar=("DESCRIPTION", "AMOUNT"), required=True)
    p.add_argument("--deposit", type=float, help="percent of total to bill now")
    p.add_argument("--deposit-paid", type=float, default=0.0)
    p.add_argument("--due-days", type=int)
    p.add_argument("--note", default="")
    p.add_argument("--date", help="invoice date YYYY-MM-DD (default today)")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    ag = load_agency(a.agency)
    sym = ag.get("currency_symbol", "")
    tax_rate = float(ag.get("tax_rate", 0) or 0)
    inv_date = date.fromisoformat(a.date) if a.date else date.today()
    due_days = a.due_days if a.due_days is not None else int(ag.get("due_days", 7))
    due = inv_date + timedelta(days=due_days)

    items = []
    for desc, amt in a.item:
        try:
            items.append((desc, float(amt)))
        except ValueError:
            sys.exit(f"Amount for '{desc}' must be a number, got '{amt}'.")
    subtotal = sum(x for _, x in items)
    tax = round(subtotal * tax_rate / 100, 2)
    total = round(subtotal + tax, 2)

    lines = []  # (label, amount) rows under the items table
    lines.append(("Subtotal", subtotal))
    if tax_rate:
        lines.append((f"Tax ({tax_rate:g}%)", tax))
    lines.append(("Total", total))
    amount_due = total
    title = "Invoice"
    if a.deposit:
        amount_due = round(total * a.deposit / 100, 2)
        title = "Deposit invoice"
        lines.append((f"Deposit due now ({a.deposit:g}%)", amount_due))
    if a.deposit_paid:
        lines.append(("Already paid", -a.deposit_paid))
        amount_due = round(amount_due - a.deposit_paid, 2)
        title = "Final invoice"
    if amount_due < 0:
        sys.exit("Amount due would be negative — check --deposit-paid.")

    number = next_number(a.out, inv_date.year, a.dry_run)
    if a.dry_run:
        print(f"[dry run] {number}: total {money(total, sym)}, due now {money(amount_due, sym)}, due by {due}")
        return

    e = html.escape
    item_rows = "\n".join(f"<tr><td>{e(d)}</td><td class='r'>{money(x, sym)}</td></tr>" for d, x in items)
    sum_rows = "\n".join(
        f"<tr class='{'strong' if lbl in ('Total',) else ''}'><td>{e(lbl)}</td><td class='r'>{money(x, sym) if x >= 0 else '−' + money(-x, sym)}</td></tr>"
        for lbl, x in lines)
    pay = "".join(f"<li>{e(m)}</li>" for m in ag.get("payment_methods", []))
    tax_line = f"<br>Tax ID: {e(ag['tax_id'])}" if ag.get("tax_id") else ""
    tax_note = "" if tax_rate else e(ag.get("tax_note", ""))

    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{number} — {e(a.client)}</title>
<style>
body{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#1b1f24;margin:0;background:#f4f6f9}}
.page{{max-width:760px;margin:32px auto;background:#fff;padding:44px 40px;border-radius:14px}}
.top{{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap}}
h1{{margin:0;font-size:28px}} .muted{{color:#5b6470;font-size:14px;line-height:1.5}}
table{{width:100%;border-collapse:collapse;margin-top:24px}} th,td{{padding:10px 0;border-bottom:1px solid #e6e9ee;text-align:left}}
.r{{text-align:right}} .strong td{{font-weight:700}}
.due{{margin-top:24px;padding:18px;border-radius:10px;background:#f4f6f9;display:flex;justify-content:space-between;font-size:20px;font-weight:800}}
@media print{{body{{background:#fff}} .page{{margin:0;padding:24px}}}}
</style></head><body><div class="page">
<div class="top">
  <div><h1>{title}</h1><div class="muted">{number}<br>Date: {inv_date.isoformat()}<br>Due: {due.isoformat()}</div></div>
  <div class="muted" style="text-align:right"><strong style="color:#1b1f24">{e(ag.get('agency_name',''))}</strong><br>{e(ag.get('owner_name',''))}<br>{e(ag.get('postal_address',''))}<br>{e(ag.get('email',''))} · {e(ag.get('phone_display',''))}{tax_line}</div>
</div>
<p class="muted" style="margin-top:28px"><strong style="color:#1b1f24">Bill to</strong><br>{e(a.client)}<br>{e(a.client_address)}<br>{e(a.client_email)}</p>
<table><thead><tr><th>Description</th><th class="r">Amount</th></tr></thead><tbody>
{item_rows}
{sum_rows}
</tbody></table>
<div class="due"><span>Amount due</span><span>{money(amount_due, sym)}</span></div>
<p class="muted">{tax_note}</p>
<h3 style="margin-bottom:6px">How to pay</h3><ul class="muted">{pay}</ul>
<p class="muted">Please use <strong>{number}</strong> as the payment reference.{(' ' + e(a.note)) if a.note else ''}</p>
<p class="muted">Thank you!</p>
</div></body></html>"""

    path = os.path.join(a.out, f"{number}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"{number} saved to {path} — amount due {money(amount_due, sym)} by {due.isoformat()}")


if __name__ == "__main__":
    main()
