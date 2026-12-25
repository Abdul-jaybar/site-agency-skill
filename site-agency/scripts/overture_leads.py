#!/usr/bin/env python3
"""Lead list for one area: businesses that publish an email and list no website (Overture Maps open data).

  pip install duckdb
  python overture_leads.py --release 2026-12-16.0 --country US --bbox=-97.95,30.10,-97.55,30.52 --out leads.csv
Releases: https://stac.overturemaps.org/catalog.json . Data (c) Overture Maps Foundation and contributors.
An email in open data is a lead, not consent: before writing to anyone, find the same address on the
business's own public page and read references/compliance.md.
Next: check each one for a website (many DO have one), then review counts, then build.
"""
import argparse, csv, os, sys
try:
    import duckdb
except ImportError:
    sys.exit("This script needs duckdb: pip install duckdb")

# Free and phone-company mailboxes (US, UK, Canada). Add the ones common in your country.
FREE = ("gmail.com hotmail.com outlook.com yahoo.com yahoo.ca shaw.ca telus.net live.ca hotmail.ca icloud.com rogers.com sasktel.net "
        "bellnet.ca live.com eastlink.ca sympatico.ca msn.com cgocable.ca bell.net me.com mymts.net cogeco.ca aol.com mts.net cogeco.net "
        "comcast.net att.net sbcglobal.net verizon.net bellsouth.net cox.net ymail.com btinternet.com hotmail.co.uk yahoo.co.uk").split()

p = argparse.ArgumentParser()
p.add_argument("--release", required=True); p.add_argument("--country", default="US", help="two-letter code")
p.add_argument("--bbox", required=True, help="xmin,ymin,xmax,ymax, written as --bbox=... because it can start with a minus sign"); p.add_argument("--out", default="leads.csv")
a = p.parse_args()
x0, y0, x1, y1 = map(float, a.bbox.split(","))
c = duckdb.connect()
c.execute("INSTALL httpfs;LOAD httpfs;SET s3_region='us-west-2';SET s3_access_key_id='';SET s3_secret_access_key='';SET s3_session_token=''")
if os.environ.get("HTTPS_PROXY"):
    c.execute(f"SET http_proxy='{os.environ['HTTPS_PROXY'].split('//')[-1].rstrip('/')}'")
    if os.environ.get("SSL_CERT_FILE"):
        c.execute(f"SET ca_cert_file='{os.environ['SSL_CERT_FILE']}'")
# A custom-domain email (info@shop.example) nearly always means they have a site, so keep only free/ISP mailboxes.
# A numbered street address drops most home-run businesses; repeated emails are chains or agencies.
rows = c.execute(f"""
  SELECT names.primary, phones[1], concat_ws(', ', addresses[1].freeform, addresses[1].locality, regexp_replace(addresses[1].region, '^[A-Z]{{2}}-', '')),
         lower(trim(emails[1])) email, basic_category, addresses[1].locality, coalesce(socials[1], ''), confidence
  FROM read_parquet('s3://overturemaps-us-west-2/release/{a.release}/theme=places/type=place/*.parquet')
  WHERE bbox.xmin BETWEEN {x0} AND {x1} AND bbox.ymin BETWEEN {y0} AND {y1} AND addresses[1].country = ?
    AND len(emails) > 0 AND coalesce(len(websites), 0) = 0 AND len(phones) > 0 AND confidence >= 0.9
    AND coalesce(operating_status, 'open') = 'open' AND brand IS NULL AND regexp_matches(addresses[1].freeform, '^[0-9]')
    AND split_part(lower(trim(emails[1])), '@', 2) IN (SELECT unnest(?))
  QUALIFY row_number() OVER (PARTITION BY lower(trim(emails[1])) ORDER BY confidence DESC) = 1
      AND count(*) OVER (PARTITION BY lower(trim(emails[1]))) <= 2
  ORDER BY confidence DESC""", [a.country, FREE]).fetchall()
with open(a.out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["#", "business", "phone", "address", "email", "category", "city", "social"])
    w.writerows([i, *r[:7]] for i, r in enumerate(rows, 1))
print(len(rows), "leads ->", a.out)
