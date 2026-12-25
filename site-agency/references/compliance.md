# Outreach and privacy rules — read before the first campaign

This is orientation, not legal advice. Rules change and vary by country; the owner is responsible for following the rules where they and their prospects are. When unsure, choose the more careful option.

## Rules that apply almost everywhere
1. **Business contacts only.** Contact businesses through the details they published for customers. Don't collect personal mobiles, home addresses or personal social profiles.
2. **Be who you are.** Real name, real agency, real contact details. Honest subject lines.
3. **Easy opt-out in every message**, and honour it immediately and permanently (`status=do_not_contact`).
4. **Small volumes, personal messages.** One-to-one messages about a site you actually built are very different from bulk spam — keep it that way. No mass blasts, no bought lists.
5. **Store only what you need** (the tracker fields) and delete leads that went cold after a few months if you don't need them.
6. **Platform rules** — WhatsApp, Instagram and Facebook restrict unsolicited bulk messaging and may ban accounts. Keep DMs personal and low volume.

## Country notes
| Where the prospect is | Email | Texts / calls / WhatsApp |
|---|---|---|
| **US** | CAN-SPAM: no deceptive subject lines, include a physical postal address, working opt-out honoured within 10 business days. | TCPA: texting mobiles with automated tools needs prior consent — send manually, one-to-one. Check the National Do Not Call Registry before cold calls. Some states have stricter rules. |
| **UK** | PECR: cold email to *limited companies/LLPs* at a corporate address is allowed with opt-out; *sole traders and partnerships* are treated like individuals and need prior consent. UK GDPR applies to any personal data (a named person's details). | Check TPS/CTPS before cold calls. Unsolicited marketing texts to sole traders need consent. |
| **EU** | ePrivacy + GDPR; many countries require prior consent for B2B cold email too (e.g. Germany is strict). Use legitimate interest carefully, keep records, offer opt-out. | Generally consent-based; phone rules vary by country. |
| **Canada** | CASL: commercial email needs consent. Implied consent can exist when the business *conspicuously publishes* its email without a "no solicitation" note and your message is relevant to their business role. Identify yourself, include mailing address, unsubscribe. | National DNCL for calls. |
| **Australia** | Spam Act: needs consent (inferred consent possible from conspicuously published business addresses when relevant), identify sender, functional unsubscribe. | Do Not Call Register. |
| **Elsewhere** | Default to: personal one-to-one message, honest identification, opt-out, stop on first "no". | Same. |

## Practical defaults the skill uses
- Ask the owner for their country and prospects' country at setup; save in `agency.json → compliance_region`.
- US prospects: include the owner's postal address in emails (a PO box works).
- UK/EU sole traders, or anywhere consent is required for the channel: prefer a phone call (where calls are allowed and the number isn't on a do-not-call list), an in-person visit, or a reply to their public enquiry form — then follow up by message once they've agreed.
- The first message on every channel, and every email from `outreach.py`, includes opt-out wording; don't remove it.
- `tracker.py` refuses to log contact with a `do_not_contact` lead, to change it back, or to add another lead with the same email or phone.
