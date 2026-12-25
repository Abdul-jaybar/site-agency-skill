# Troubleshooting

| Problem | Fix |
|---|---|
| Vercel shows 404 | Root Directory must be `sites/<slug>` (Method A) and the file must be named exactly `index.html`. |
| Vercel tries to build / fails on build | Framework preset → **Other**, leave Build Command and Output Directory empty. |
| Site looks broken on phone | Rebuild with `build_site.py` (don't hand-edit the HTML); screenshot at 390 px. |
| Photo doesn't load | Check the id in `photo-library.json`; test `https://images.unsplash.com/photo-<id>?w=400`. Swap for another id. |
| Emails land in spam | Set up SPF/DKIM/DMARC, lower daily volume, remove links other than the demo, no attachments. |
| WhatsApp button opens wrong number | `wa.me/` needs the full international number, digits only (e.g. `447700900123`, no `+`, spaces or leading 0). |
| Email button does nothing | Phone/computer has no mail app configured — the WhatsApp option is the backup; the email address is also printed in plain text. |
| Changes don't show | Hard refresh (Ctrl/Cmd+Shift+R). Confirm the push reached GitHub and Vercel shows a new deployment. |
| Push to GitHub rejected | Pull first (`git pull --rebase`), then push. Never force-push over someone else's work. |
| `tracker.py: command not found` | Run with `python3 scripts/tracker.py …` from the skill folder or give the full path. |
| Tracker is in Google Drive instead | Export the sheet as CSV to `tracker.csv`, run the script, re-import — or just edit the sheet directly using the same columns. |
| Invoice number skipped/duplicated | Never edit `invoices/counter.json` by hand except to set the very first number. If a mistake happens, issue a credit note rather than reusing a number. |
| Claude invented a detail on a site | Remove it, and remind Claude: only facts from the tracker/public listing; unknowns marked `[CHECK]`. |
| Prospect asks to be left alone | `python scripts/tracker.py update <id> --status do_not_contact` — and take their demo down if they ask. |
