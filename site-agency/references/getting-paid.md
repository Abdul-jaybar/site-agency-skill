# Getting paid, by country

General options that work almost everywhere: **bank transfer** (cheapest), **Stripe Payment Links** or **PayPal invoices** (card payments, small fee), **Wise** (cross-border). Put the owner's chosen methods in `agency.json → payment_methods`; `invoice.py` prints them on every invoice.

Fees and availability change — tell the owner to check current terms on the provider's site.

| Country/region | Common for small B2B | Notes |
|---|---|---|
| United States | ACH bank transfer, Zelle (small amounts, trusted clients), Stripe, PayPal, Square invoices | Freelancers usually report income on Schedule C; keep every invoice. |
| United Kingdom | Bank transfer (Faster Payments, sort code + account), Stripe, PayPal, SumUp invoices | VAT registration only above the threshold; sole traders register with HMRC for Self Assessment. |
| EU | SEPA transfer (IBAN), Stripe, PayPal, Mollie (NL/BE/DE) | Invoices usually need sequential numbers, both parties' addresses, and VAT info if registered. |
| Canada | Interac e-Transfer, Stripe, PayPal, Square | GST/HST registration above the small-supplier threshold. |
| Australia / NZ | Bank transfer (BSB/acc; NZ acc no.), PayID (AU), Stripe, Square | AU: include ABN on invoices. GST registration above threshold. |
| India | UPI, NEFT/IMPS bank transfer, Razorpay | GST registration above threshold; include GSTIN if registered. |
| Pakistan | Bank transfer (IBAN), JazzCash, Easypaisa, Raast | Payoneer/Wise for foreign clients. |
| Nigeria | Bank transfer, Paystack, Flutterwave | |
| Kenya | M-Pesa (Paybill/Till), bank transfer | |
| South Africa | EFT, PayFast, Yoco, SnapScan | |
| UAE / Saudi Arabia | Bank transfer (IBAN), Stripe (UAE), Tap, mada/STC Pay (KSA) | VAT 5% (UAE) / 15% (KSA) if registered. |
| Philippines | GCash, Maya, bank transfer | |
| Brazil | Pix, boleto | |
| Mexico | SPEI transfer, Mercado Pago, OXXO Pay | |

## Simple rules
- Deposit before work, balance before handing over the domain/final files.
- Payment due in 7 days is normal for small jobs. A polite reminder at day 8, another at day 15.
- Keep a copy of every invoice and every payment confirmation. Set aside a share of each payment for tax.
- This table is general orientation, not tax or legal advice.
