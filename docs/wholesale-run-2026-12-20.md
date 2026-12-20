# Wholesale order runbook: 20 December 2026

How to turn one wholesale order email into a checked reply and an attachment-ready
order folder with one tool. The order path stays by email. `PAYMENT_URL` stays empty.
The tool sends no email, takes no payment and makes no network call.

## Fixed terms

- Wholesale is 50% of listed retail on every tier: CREW $4.50 (retail $9.00),
  ARCHITECT $7.50 (retail $15.00), BROADCAST $12.50 (retail $25.00).
- Minimum order: 10 copies, mixed tiers allowed.
- Counts must be whole numbers and tiers must be CREW, ARCHITECT or BROADCAST.
- One wholesale copy is one customer copy of one tier.
- One extra demo copy of each ordered tier is allowed for in-store demonstration
  only. Demo copies are not for sale.
- No printed copies, no shipping and no online resale.
- No income promise.
- Order email: `mizeandmagic@outlook.com`, subject "Resonance wholesale order".
- Payment stays manual: send a total first, then send a payment link. Do not send
  files before payment is confirmed.

## What the tool needs

- Run it with `.venv/bin/python` (Python 3 with ReportLab).
- Source files in `downloads/`: `CREW/`, `ARCHITECT/`, `BROADCAST/`, `zips/`,
  `resonance-shelf-talker-a6.pdf`, `resonance-shelf-talker-a5.pdf`,
  `resonance-shop-taster.pdf`, `resonance-shop-taster-letter.pdf`.
- Fonts in `pack/fonts/` for the licence PDF. If Barlow is missing, the PDF uses
  built-in Helvetica instead.
- The order folder defaults to `orders/wholesale/<shop-slug>-<date>/`. `orders/`
  is ignored by git and holds paid files and shop details. Keep it private.
- The tool refuses to overwrite an existing folder. It checks every input and
  source file before it writes the folder, so a failed run leaves no partial folder.

## Steps from email arriving to files going back

1. Read the email. Check the shop name, the shop contact email and the copy count
   for each tier. Use the wholesale order form from the Shops page if it is attached.
2. Check the order against the terms: minimum 10 copies in total, whole numbers,
   and only CREW, ARCHITECT or BROADCAST.
3. Run the tool with the shop name, shop email, order date and counts. Example for
   the $73.00 order:

   ```bash
   .venv/bin/python tools/wholesale_order.py \
     --shop "Vesper Games" \
     --email "orders@vesper.example" \
     --date 2026-12-20 \
     --out orders/wholesale/vesper-games-2026-12-20 \
     CREW=4 ARCHITECT=4 BROADCAST=2
   ```

   `--out` is optional and defaults to `orders/wholesale/<shop-slug>-<date>`.
   `--date` is optional and defaults to today. Tier names are not case sensitive.
   If the order breaks a rule, the tool prints the problem in plain words, exits
   with code 2 and writes nothing. Fix the counts or details and run it again.
4. Read the tool output. It shows the order, the total, the reply email, the output
   folder, the exact file list with bytes, and the total folder size. For the
   example it shows total `$73.00 USD`, 73 files and 21,975,006 bytes (about 22 MB).
5. Copy the reply email from the tool output, check the total, and send it to the
   shop. It gives the total and says a payment link follows. Do not attach files
   yet. Send the payment link in the next email.
6. When payment is confirmed, check that the amount received matches the total.
   Send the delivery email and attach every file in the order folder. If the mail
   provider rejects the attachment size, split the attachments across two emails
   or send a private download link to the shop only. Never post the order folder
   or the paid files publicly. Keep the folder private; delete it after sending if
   you do not need a local copy.
7. Do not commit the order folder. Do not publish paid files. Do not change
   `PAYMENT_URL`, Render settings, sales or store code, or the tier PDFs and ZIPs.

## What goes in the order folder

For the tiers ordered, the tool copies:

- Every tier PDF for those tiers, as one flat set of files with no loose SVG or PNG.
  For example, BROADCAST includes the CREW and ARCHITECT tier PDFs as well.
- One prebuilt ZIP for each tier ordered.
- Shelf talker A6 and A5, and counter taster A4 and US Letter.
- `licence-note.txt` and `licence-note.pdf`.

For the example order (all three tiers) that is 64 tier PDFs, 3 tier ZIPs, 4 shop
print PDFs and 2 licence files: 73 files in one folder, 21,975,006 bytes in the
test run. Every copied tier PDF and ZIP is byte-identical to the source file.
The licence note names the shop, the copy count per tier, the total, the tier files
allowed, one extra demo copy of each ordered tier, and the terms: no printing by
Resonance, no printed copies, no shipping, no online resale, no income promise.

## Exact words of the two emails

### Email 1: reply with the total (the tool prints this exact text)

For the $73.00 example the tool prints this text. For another order the tool fills
the shop name, shop email, counts, line totals and total; all other words stay the
same.

```text
To: orders@vesper.example
Subject: Resonance wholesale order: total $73.00 USD

Hello Vesper Games,

Thank you for your wholesale order. Your total is $73.00 USD for 10 copies:
- 4 CREW at $4.50 each: $18.00
- 4 ARCHITECT at $7.50 each: $30.00
- 2 BROADCAST at $12.50 each: $25.00

This uses the 50% wholesale price on every tier. Your order meets the 10 copy minimum.

A payment link follows in my next email. Please wait for that link before you pay. After payment, I will email the tier PDFs, your licence note, the shelf talker and the counter taster.

Thank you,
Resonance
```

### Email 2: delivery after payment

Use these exact words. Replace only the bracketed fields. Keep the rest word for
word.

```text
To: [shop email]
Subject: Your Resonance wholesale order files

Hello [shop name],

Thank you for your payment of [$total] USD for [order summary]. Your order is now ready.

Attached are the files for your wholesale order:
- Tier PDFs and tier ZIPs for the tiers ordered: [copy summary].
- Your licence note: licence-note.pdf and licence-note.txt.
- Shelf talker: resonance-shelf-talker-a6.pdf and resonance-shelf-talker-a5.pdf.
- Counter taster: resonance-shop-taster.pdf and resonance-shop-taster-letter.pdf.

Your licence covers the copies you ordered, plus one extra demo copy of each tier you ordered for in-store demonstration only. Demo copies are not for sale. The licence does not include printed copies, shipping, extra copies or online resale. No income promise is made.

Please keep the licence note with your order files for your records.

Thanks,
Resonance
```

For the $73.00 example, fill the fields as: shop email
`orders@vesper.example`, shop name `Vesper Games`, total `73.00`, order summary
`4 CREW, 4 ARCHITECT and 2 BROADCAST copies`, copy summary
`4 CREW, 4 ARCHITECT and 2 BROADCAST`.

## What to check before sending

Before sending email 1 (the reply with the total):

- Shop name and shop email are copied correctly from the order email.
- The tier counts match the shop email and pass the tool checks: 10 copies or more,
  whole numbers, and only CREW, ARCHITECT or BROADCAST.
- The total is correct at 50% wholesale. For the example: $18.00 + $30.00 + $25.00
  = $73.00 USD.
- The reply gives the total and says a payment link follows. It promises no income
  and carries no em dash or en dash.
- No files are attached to this first reply.

Before sending email 2 (the delivery email):

- Payment is confirmed and the amount received matches the total.
- Open `licence-note.pdf` and read it. Check the shop name, the copy count per tier,
  the total, the tier files allowed, one extra demo copy of each ordered tier, no
  printing, no shipping, no online resale, and no income promise. Check it has no
  em dash or en dash.
- The shop name and counts in `licence-note.pdf` and `licence-note.txt` match the
  order and the reply email.
- Attach every file in the order folder. The printed file list must match the
  folder exactly. For the example it is 73 files and 21,975,006 bytes (about 22 MB),
  below a typical 25 MB mail limit. If the mail provider rejects it, split the
  attachments or use a private link for the shop only.
- The folder has no loose SVG or PNG files. Those extras stay inside the tier ZIPs.
- The tier PDFs and ZIPs were not edited or regenerated by the tool.
- The licence note PDF is one page and opens and reads correctly.
- Never commit or publish the order folder, paid PDFs or paid ZIPs. Do not change
  `PAYMENT_URL`, Render settings, sales or store code, or the tier PDFs and ZIPs.

## Test orders run on 20 December 2026

No real email was sent and no payment was taken.

1. Example order: `CREW=4 ARCHITECT=4 BROADCAST=2`, 10 copies, `$73.00 USD`.
   Result: exit 0, reply email and licence note written, 73 files in the folder,
   21,975,006 bytes. The licence PDF is one page and reads correctly. The printed
   file list matches the folder exactly.
2. Below minimum: `CREW=4 ARCHITECT=4 BROADCAST=1`, 9 copies.
   Result: exit 2, no folder written, stderr:
   `Minimum order is 10 copies. This order has 9 copies.`
3. Made-up tier: `CREW=4 ARCHITECT=4 SIDEREAL=2`.
   Result: exit 2, no folder written, stderr:
   `Tier "SIDEREAL" does not exist. Use CREW, ARCHITECT or BROADCAST.`
4. Extra failure checks: `CREW=4.5` gives `Count for CREW must be a whole number.`;
   `BROADCAST=-1` gives `Count for BROADCAST cannot be negative.`; empty shop name,
   bad email, duplicate tier and missing `=` each give a plain message; an existing
   output folder is refused without writing into it.

## Checks for the tool

```bash
.venv/bin/ruff check tools/wholesale_order.py tools/test_wholesale_order.py
.venv/bin/ruff format --check tools/wholesale_order.py tools/test_wholesale_order.py
.venv/bin/python tools/test_wholesale_order.py
.venv/bin/python tools/check_rules.py
```

The new tool and tests pass ruff. The unittest file has 8 tests and all pass.
The rule checker has 4,608 checks and 0 errors. The local headless suite has 15
scripts, 2,978 checks and 0 errors. The live headless suite has 15 scripts, 2,978
checks and 0 errors. No live page changed. The only live change is the repo push
that GitHub Pages serves: the tool, its tests and this runbook are added to the
repository. The tier PDFs, tier ZIPs, paid download gate, Render settings, sales
and store code, and `PAYMENT_URL` are unchanged.
