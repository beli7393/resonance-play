# Order reply templates, 27 December 2026

**Status:** templates only. Nothing sent. This file has no payment link. Order address: mizeandmagic@outlook.com.

**Updated 27 December 2026:** adds reply 5 (wholesale box) and reply 6 (two or more packs), a first-order checklist below, and a spam folder line in the delivery line. Checked against `order.html`, `shops.html`, `terms.html` and the home page FAQ on 27 December 2026.

**Use:** answer an order email with one pasted reply. Each reply gives the pack or box, the price or total, what the buyer gets, the delivery line, the refund line from the Terms and refunds page, and where to send payment. Plain words, no hype, no dashes, no claims about value or profit.

## Before the first order

1. **Make one payment link.** Open checkout is off on the site (`PAYMENT_URL` is empty), so the link comes in Dave's email reply. `PAYMENT_STEPS.md` has the free Ko-fi shop steps for the three single packs. For a wholesale box or two packs, the link must charge the exact total in the reply (for example, a Stripe or PayPal link, or a Ko-fi product at that price).
2. **Find the order email in Outlook.** Search `Resonance order` or `Resonance wholesale order`. Order form emails have the subject `Resonance order - CREW ($9)`, `Resonance order - ARCHITECT ($15)` or `Resonance order - BROADCAST ($25)`. The order block on the free pages uses a longer subject that starts the same way and lists the files. The shop email link and the wholesale choice on the order page use the subject `Resonance wholesale order`.
3. **Reply from mizeandmagic@outlook.com**, the same address the buyer wrote to. Paste the payment link at `[PAYMENT LINK]`. Never ask for card or bank details by email.
4. **After the payment is matched, send the files.** Use `launch/07-fulfillment-email.md` (ZIP sizes and SHA-256 updated 27 December 2026). For a wholesale box, run `tools/wholesale_order.py` to build the order folder with the licence note, shelf talker, counter taster and file list (usage at the top of the file). After payment, send the tier ZIP links from the private wholesale link list in `launch/07-fulfillment-email.md` (only the tiers ordered) and attach the licence note, shelf talker and counter taster, or attach every file in the order folder. Do not send any file or download link before the payment is matched.

## How to use

1. Pick the reply for what the buyer asked for: reply 1 (CREW, $9), reply 2 (ARCHITECT, $15), reply 3 (BROADCAST, $25), reply 5 (wholesale box, 10 copies or more) or reply 6 (two or more packs). Use reply 4 for a wrong or broken file, a wrong pack or a missing link.
2. Replace `[BUYER NAME]` with the buyer's name. Keep the pack, price and file list as written. In reply 5, fill the shop name, the copy counts, the sums and the total.
3. Place your payment link at `[PAYMENT LINK]` before you send. Use one link. The link must charge the exact total in the reply. This file has no payment link.
4. Send the reply from mizeandmagic@outlook.com, the same address the buyer wrote to.
5. When the buyer replies with a payment reference, match the payment and send the files with the delivery email template in `launch/07-fulfillment-email.md`. Do not send the files before the payment is matched.

## Facts used

- Prices: CREW $9, ARCHITECT $15, BROADCAST $25 (USD). No price changed.
- Two or more packs: the total is the sum of the pack prices (CREW $9 + BROADCAST $25 = $34). One ZIP file per pack. The site has no bundle price.
- Wholesale prices: CREW $4.50, ARCHITECT $7.50, BROADCAST $12.50 per copy (USD), 50% of listed retail. Minimum 10 copies in any mix. Shops page example: 4 CREW + 4 ARCHITECT + 2 BROADCAST = 10 copies = $18.00 + $30.00 + $25.00 = $73.00 (checked 27 December 2026).
- Wholesale includes (Shops page): the tier PDFs ordered, the shop stock licence (supply the copies you ordered to customers in your shop, as PDFs by email or as printed copies), one extra demo copy of each tier ordered plus free First Signal demo copies for your tables, the shelf talker (A6 and A5 PDFs), the counter taster (A4 and US Letter PDFs) and a licence note by email that names the shop and the number of copies ordered.
- Wholesale not included (Shops page): printed copies, shipping, extra copies beyond the order, online PDF resale, marketplaces, file sharing or sales outside the shop; no exclusive rights; no income promise.
- Where to send payment: the buyer pays through the payment link in this reply. Online checkout is off on the site (`PAYMENT_URL` is empty), so the link comes in Dave's email reply. Never ask for card or bank details by email.
- Delivery line for single packs (home page FAQ): after the buyer pays and replies with the payment reference and pack name, Dave matches the payment and emails the ZIP. The ZIP usually arrives within one business day of the order email. The ZIP comes from mizeandmagic@outlook.com.
- Delivery line for wholesale (Shops page): after payment we email the tier PDFs, licence note, shelf talker and taster. The Shops page gives no delivery time, so the wholesale reply gives none.
- Refund line (Terms and refunds page): if a file is wrong or will not open, we send a new file or a fixed link. If that does not fix the problem, we refund the money paid for that pack. The buyer does not need to give a reason. A refund goes back to the same payment method.
- Wrong pack or no link (Terms and refunds page): write from the order email address with the pack name and what is wrong. Check the spam or junk folder first, and look for mail from mizeandmagic@outlook.com.
- File counts (site prices table, checked 23 December 2026): CREW 28 PDFs. ARCHITECT 51 files: 44 PDFs, 6 SVG card frames, 1 PNG card background. BROADCAST 79 files: 72 PDFs, 6 SVG card frames, 1 PNG card background.

## Reply 1: CREW ($9)

```text
Subject: Resonance order reply: CREW ($9 USD)

Hi [BUYER NAME],

Thanks for your order email. Here is the total and what you get.

Pack: CREW
Total: $9 USD
What you get: the complete base game, 28 PDF files: the rulebook with the solo mode for one crew, 90 card faces, 4 crew boards, 4 tile sheets, the tokens sheet, the quick reference and the printing guide. Every PDF comes in A4 and US Letter, in colour and low ink. All files come in one ZIP file.
Where to pay: use the payment link in this email. [PAYMENT LINK]
After you pay: reply to this email with your payment reference and the pack name CREW.
Delivery: after I match your payment, I email the ZIP to this address. The ZIP usually arrives within one business day of your order email. I send it from mizeandmagic@outlook.com, so check your spam or junk folder if you do not see it.
Refund: if a file is wrong or will not open, I send a new file or a fixed link. If that does not fix the problem, I refund the money you paid for that pack. You do not need to give a reason.

Reply to this email if you have any questions.

Dave
mizeandmagic@outlook.com
```

## Reply 2: ARCHITECT ($15)

```text
Subject: Resonance order reply: ARCHITECT ($15 USD)

Hi [BUYER NAME],

Thanks for your order email. Here is the total and what you get.

Pack: ARCHITECT
Total: $15 USD
What you get: everything in CREW, 51 files in all: 44 PDF files, 6 SVG card frames and 1 PNG card background. The extra files are 24 blank card frames, 3 tile template sheets, the Maker Guide (8 pages on A4, 9 on US Letter) and Campaign Book Two: The Long Echo (12 pages, 3 solo missions). It adds design tools, not new printed cards. Every PDF comes in A4 and US Letter, in colour and low ink. All files come in one ZIP file.
Where to pay: use the payment link in this email. [PAYMENT LINK]
After you pay: reply to this email with your payment reference and the pack name ARCHITECT.
Delivery: after I match your payment, I email the ZIP to this address. The ZIP usually arrives within one business day of your order email. I send it from mizeandmagic@outlook.com, so check your spam or junk folder if you do not see it.
Refund: if a file is wrong or will not open, I send a new file or a fixed link. If that does not fix the problem, I refund the money you paid for that pack. You do not need to give a reason.

Reply to this email if you have any questions.

Dave
mizeandmagic@outlook.com
```

## Reply 3: BROADCAST ($25)

```text
Subject: Resonance order reply: BROADCAST ($25 USD)

Hi [BUYER NAME],

Thanks for your order email. Here is the total and what you get.

Pack: BROADCAST
Total: $25 USD
What you get: everything in ARCHITECT, 79 files in all: 72 PDF files, 6 SVG card frames and 1 PNG card background. The extra files are the Deep Sky expansion (2 crews, 18 station cards, 3 scenarios, a rulebook of 12 pages), the Aurora Wake mini expansion (24 station cards, 6 mission cards), Designer's Notes (5 pages) and a group print licence for up to 12 players and for free library and community sessions. Every PDF comes in A4 and US Letter, in colour and low ink. All files come in one ZIP file.
Where to pay: use the payment link in this email. [PAYMENT LINK]
After you pay: reply to this email with your payment reference and the pack name BROADCAST.
Delivery: after I match your payment, I email the ZIP to this address. The ZIP usually arrives within one business day of your order email. I send it from mizeandmagic@outlook.com, so check your spam or junk folder if you do not see it.
Refund: if a file is wrong or will not open, I send a new file or a fixed link. If that does not fix the problem, I refund the money you paid for that pack. You do not need to give a reason.

Reply to this email if you have any questions.

Dave
mizeandmagic@outlook.com
```

## Reply 4: wrong pack, broken file or no link

Use this when the buyer got the wrong pack, a file will not open or is damaged, or the download link is missing. Fill the three brackets. If the buyer wrote from a different address than the order, ask them to reply from the order email address.

```text
Subject: Resonance order problem: [PACK NAME]

Hi [BUYER NAME],

Thanks for your email. I will fix this.

Order: [PACK NAME] ([PRICE] USD)
Problem: [wrong pack / broken file / no link]
What I will send: [the right pack / a new ZIP / a new download link]

I send it to this email address. The new file or link usually arrives within one business day of your email.

If the new file or link still does not fix the problem, I refund the money you paid for that pack. You do not need to give a reason. A refund goes back to the same payment method you used.

Please check your spam or junk folder first, and look for mail from mizeandmagic@outlook.com. If you cannot find it, reply to this email.

Dave
mizeandmagic@outlook.com
```

## Reply 5: wholesale box (10 copies or more)

Use this when a shop sends a wholesale order by the shop email link, the wholesale order form or the wholesale choice on the order page. Fill the shop name, the copy counts, the sums and the total. Delete any tier line with 0 copies. The total must be 10 copies or more. The example below is the Shops page example order: 4 CREW + 4 ARCHITECT + 2 BROADCAST.

```text
Subject: Resonance wholesale order: total $73.00 USD

Hi [BUYER NAME],

Thanks for your wholesale order for [SHOP NAME]. Here is your total and what you get.

Shop: [SHOP NAME]
Order: 4 CREW copies, 4 ARCHITECT copies, 2 BROADCAST copies (10 copies, minimum 10)
- 4 CREW at $4.50 each: $18.00
- 4 ARCHITECT at $7.50 each: $30.00
- 2 BROADCAST at $12.50 each: $25.00
Total: $73.00 USD
What you get: the tier PDFs for each tier you ordered, the shop stock licence, one extra demo copy of each tier ordered plus free First Signal demo copies for your tables, the shelf talker (A6 and A5 PDFs), the counter taster (A4 and US Letter PDFs) and a licence note that names your shop and the number of copies ordered.
Not included: printed copies, shipping, extra copies beyond your order, online resale and sales outside your shop. No income promise.
Where to pay: use the payment link in this email. [PAYMENT LINK]
After you pay: reply to this email with your payment reference and the quantities you ordered.
Delivery: after I match your payment, I email private download links for the tier ZIPs you ordered, your licence note, the shelf talker and the counter taster to this address. I send them from mizeandmagic@outlook.com, so check your spam or junk folder if you do not see them.
Refund: if a file is wrong or will not open, I send a new file or a fixed link. If that does not fix the problem, I refund the money you paid for that order. You do not need to give a reason.

Reply to this email if you have any questions.

Dave
mizeandmagic@outlook.com
```

## Reply 6: two or more packs (one copy each)

Use this when a buyer asks for two or three packs. The site has no bundle price: the total is the sum of the pack prices. The example below uses CREW ($9) and BROADCAST ($25). Swap the pack names, prices and ZIP lines for the packs ordered.

```text
Subject: Resonance order: total $34.00 USD

Hi [BUYER NAME],

Thanks for your order email. Here is your total and what you get.

Packs: CREW ($9 USD) and BROADCAST ($25 USD)
Total: $34.00 USD
What you get: one ZIP file for each pack: Resonance_CREW_v1.0.zip (28 PDFs) and Resonance_BROADCAST_v1.0.zip (79 files: 72 PDFs, 6 SVG, 1 PNG). Every PDF comes in A4 and US Letter, in colour and low ink. BROADCAST includes the group print licence for up to 12 players and for free library and community sessions.
Where to pay: use the payment link in this email. [PAYMENT LINK]
After you pay: reply to this email with your payment reference and the pack names CREW and BROADCAST.
Delivery: after I match your payment, I email both ZIPs to this address. The ZIPs usually arrive within one business day of your order email. I send them from mizeandmagic@outlook.com, so check your spam or junk folder if you do not see them.
Refund: if a file is wrong or will not open, I send a new file or a fixed link. If that does not fix the problem, I refund the money you paid for that pack. You do not need to give a reason.

Reply to this email if you have any questions.

Dave
mizeandmagic@outlook.com
```

## Check before you send

- The pack or box and the price match the order email: CREW $9, ARCHITECT $15, BROADCAST $25, two or more packs at the sum of the pack prices, or a wholesale box at $4.50 / $7.50 / $12.50 per copy with 10 copies or more.
- `[BUYER NAME]` is replaced, and in reply 5 the shop name, copy counts and sums add up to the total.
- The payment link is in place for replies 1, 2, 3, 5 and 6, with no extra links, and it charges the exact total in the reply.
- Reply 5 carries no download link before payment. Wholesale download links go only in the delivery email after the payment is matched, and only for the tiers the shop ordered.
- The file list matches the pack in the site prices table.
- No value, profit, hype or delivery time beyond the lines above.
- No em dashes or en dashes.
