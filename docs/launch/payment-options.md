# Free payment options for Resonance

The site has one payment value: `PAYMENT_URL` in `payment-config.js`. It stays empty until Dave picks a route. With no link set, buyers order by email at mizeandmagic@outlook.com. The order page keeps the email order path open when a link is set and when the provider page will not load.

This page compares only routes with no monthly fee:

1. Ko-fi Shop
2. PayPal.Me link
3. Venmo business profile

Fees were checked on the official pages on 22 December 2026. Fees can change. Check the linked fee page before setting prices. No account was created, no link was posted, and no payment was made for this review.

| Route | Monthly fee | Seller fee (US) | Buyer fee | Automatic file delivery | Main limit |
| --- | --- | --- | --- | --- | --- |
| Ko-fi Shop | $0 | 5% Ko-fi fee on shop sales plus payment processor fees | $0 extra | Yes | Dave handles tax and refunds; 5% fee |
| PayPal.Me link | $0 | 2.99% for US business Goods & Services; confirm the fixed fee; add 1.50% for international sales | $0 extra | No; Dave emails files | Buyer needs a PayPal account; no storefront |
| Venmo business profile | $0 | 1.9% + $0.10 per payment of $1.00 or more | $0 | No; Dave emails files | US only; no storefront or file delivery |

## 1. Ko-fi Shop

**What it is.** A free Ko-fi shop page that lists products and takes payment through Dave's own PayPal or Stripe account. One shop link opens all three tiers.

**What Dave must do, step by step**

1. Create a free Ko-fi account at [ko-fi.com](https://ko-fi.com/). Stay on the Free or Standard plan. Both cost $0 per month. Do not pick Gold ($12 per month).
2. Connect PayPal or Stripe in Ko-fi settings. Ko-fi sends sale money straight to that account. PayPal works in more countries. Stripe works in about 40 countries.
3. Open Ko-fi Shop and add three digital products: CREW, ARCHITECT and BROADCAST. Set prices to $9, $15 and $25 USD. Upload the paid ZIP and a preview image for each tier from Dave's local paid files. Do not add paid files to this repo. Keep each product as a digital download. Free plan limits: 2 GB per item, 25 GB total, 600 items.
4. Add shop terms. Tell buyers what each tier includes, that delivery is by download, and how to ask for a refund or help. Ko-fi asks buyers to agree to the terms before checkout. Set the shop contact email to mizeandmagic@outlook.com. Check the default receipt email too.
5. Copy the shop link, such as `https://ko-fi.com/yourname/shop`. Open it in a private window without buying. Check that all three tiers show the right price, files and description.
6. Paste that one link into `PAYMENT_URL` in `payment-config.js`. Keep the one value. Commit and deploy. Open `order.html`. Check that the online bar says "The buyer pays on the provider's page." Check that the email bar and order form still work.
7. Use the Ko-fi Orders tab and email alerts to track sales. Ko-fi delivers the files. Dave does not need to email ZIP files for paid tier orders. Keep wholesale orders on the email path.

**Fees**

- **Buyer:** pays the listed price. Ko-fi charges no buyer fee. The buyer's card or bank may charge a currency conversion fee.
- **Dave:** 5% of each Shop sale to Ko-fi on both Free and Standard plans. Payment processor fees are extra. Ko-fi says normal processor fees apply. These depend on the country and payment method. For example, a US card payment can cost about 3% + $0.30.
- **Example with 5% + 3% + $0.30:** CREW $9 -> $1.02 fee, about $7.98 paid out. ARCHITECT $15 -> $1.50 fee, about $13.50. BROADCAST $25 -> $2.30 fee, about $22.70. Actual processor fees can be lower or higher.

**Digital files**

Yes. Ko-fi delivers digital files automatically. Buyers see a thank-you screen and get a receipt email with download links. Logged-in buyers download at once. Buyers who are not logged in must create a Ko-fi account. Ko-fi keeps buyer access when Dave updates a file.

**What it cannot do**

- Ko-fi is not the merchant of record. It does not collect or pay sales tax or VAT for Dave. Ko-fi has a tax setting that can add a set percentage to shop items, but Dave must work out what tax applies and send it to the tax office. Check local tax rules before selling.
- Ko-fi does not process refunds or handle disputes for Dave. Ko-fi says the creator is the seller and buyer disputes go between the creator and buyer. Dave must set a refund policy and pay refunds through his own PayPal or Stripe account.
- It cannot take payment on the Resonance site. Buyers go to the Ko-fi page.
- The free and Standard shop limits apply: 600 items, 25 GB total storage, 2 GB per item. The 5% fee applies to Shop sales even on the Free plan.
- Wholesale quantities and custom totals stay on the email path.

Sources: [Ko-fi pricing](https://ko-fi.com/pricing), [Ko-fi Shop help](https://help.ko-fi.com/hc/en-us/articles/360009712917-Ko-fi-Shop-Sell-digital-physical-products), [Ko-fi tax help](https://help.ko-fi.com/hc/en-us/articles/10792069957661-How-Tax-Works-on-Ko-fi).

## 2. PayPal.Me link

**What it is.** A free personal PayPal link. The buyer opens it and types the amount. It has no product list.

**What Dave must do, step by step**

1. Use Dave's PayPal business account. PayPal.Me works on all account types, but a business account can only take Goods & Services payments. Do not use Friends and Family for paid orders.
2. Go to [paypal.me](https://www.paypal.me/), sign in and claim one link. One link is allowed per PayPal account. The name cannot be changed in account settings. Dave can turn the link off. PayPal says to contact PayPal to ask for a change. Pick a name he can keep. Use letters and numbers only, up to 20 characters.
3. Set the link's default currency to USD. Open the link in a private window without paying. Check that it asks the buyer for an amount and uses Goods & Services.
4. Write the order steps for buyers: open the link, enter $9 for CREW, $15 for ARCHITECT or $25 for BROADCAST, and add the tier and email in the note. The buyer must have a PayPal account.
5. Paste the link into `PAYMENT_URL` in `payment-config.js`. Keep one value. Commit and deploy. Check the order page online bar and email fallback.
6. After each payment, find it in PayPal. Read the note and match the payment. Email the right ZIP to the buyer by hand. Keep a record of the payment reference.

**Fees**

- **Buyer:** PayPal.Me has no extra fee for the buyer. The buyer must have a PayPal account. The buyer's card or bank may add a currency conversion fee.
- **Dave:** setup is free and there is no monthly fee. PayPal's US business fee page lists 2.99% for "Send/Receive Money for Goods and Services". The same page lists $0.49 USD in its commercial fixed fee table. Confirm the exact fee shown in Dave's PayPal account before setting prices. International commercial payments add 1.50%. Currency conversion can also cost extra.
- **Examples at 2.99%:** $9 -> $0.27; $15 -> $0.45; $25 -> $0.75. If the $0.49 fixed fee also applies, the fees are $0.76, $0.94 and $1.24. Add 1.50% for an international buyer before any fixed fee.

**Digital files**

No. PayPal.Me has no file upload or download page. Dave must email the ZIP after matching the payment. The buyer gets no download link from PayPal.Me. Set clear reply timing in the order email. The site makes no timing promise.

**What it cannot do**

- It cannot show a shop page, product list, cart, shipping, discount codes, invoice line items or subscriptions. PayPal has separate invoicing tools, but a PayPal.Me link does not show a catalog.
- It cannot deliver digital files automatically or calculate tax.
- It cannot take payment without a PayPal account. PayPal.Me does not offer guest checkout.
- It cannot give Dave more than one link per PayPal account. The link name cannot be changed in account settings; Dave can turn the link off or ask PayPal support for a change.
- A business account link takes Goods & Services only. PayPal seller protection for digital files is limited and not guaranteed.
- Dave handles tax and refunds himself.
- PayPal.Me may not work in every country. Check that buyers in the target countries can use it.

Sources: [PayPal business fees](https://www.paypal.com/us/business/paypal-business-fees), [PayPal.Me FAQ](https://www.paypal.com/us/cshelp/article/paypalme-frequently-asked-questions-help432), [How to pay with PayPal.Me](https://www.paypal.com/us/cshelp/article/how-do-i-pay-using-paypalme-help276).

## 3. Venmo business profile

**What it is.** A free business profile on Venmo. It sits next to a personal Venmo account and takes payments from US Venmo users.

**What Dave must do, step by step**

1. Check the basics: a US mobile number, a US bank account to receive money, an SSN or EIN for tax checks, and ID for identity checks. Venmo is US only.
2. Create or open a Venmo account. In the app, tap **Create a business profile** under the Me tab or in Settings. Venmo requires a personal profile too. Venmo allows one business profile.
3. Follow the prompts for the business name, username, description, category, address and contact details. Enter the SSN or EIN when asked. Publish the profile. Finish identity verification in the app and link a US bank account for payouts.
4. Copy the business profile link or QR code. Open it in a private window without paying. Check that it points to the business profile, not the personal one. Tell buyers to enter $9, $15 or $25 and add the tier and email in the note.
5. Paste the link into `PAYMENT_URL` in `payment-config.js`. Keep one value. Commit and deploy. Check the order page online bar and email fallback.
6. After each payment, match the note and amount in the business profile. Email the matching ZIP by hand. Keep a record of the payment reference.

**Fees**

- **Buyer:** pays $0 in Venmo business profile fees. Venmo says a buyer who pays a business profile with a credit card does not pay Venmo's normal 3% credit card fee.
- **Dave:** $0 monthly. Venmo charges 1.9% + $0.10 for each payment of $1.00 or more sent to the business profile from another Venmo account.
- **Examples:** $9 -> about $0.27 fee, about $8.73 paid out. $15 -> about $0.39 fee, about $14.62 paid out. $25 -> about $0.58 fee, about $24.43 paid out.
- Venmo does not refund seller fees when Dave refunds a payment. The fee for Tap to Pay is higher; a payment link does not use Tap to Pay.

**Digital files**

No. Venmo has no storefront or file download page. Dave must email the ZIP by hand after matching the payment. The buyer gets no automatic file link.

**What it cannot do**

- It cannot take payment from buyers outside the US. Venmo is US only.
- It cannot show a product catalog, cart, file hosting, download page, tax lines or automatic delivery.
- It cannot work without a personal Venmo account. Venmo requires phone verification, identity verification, an SSN or EIN, and a US bank account.
- Purchase protection for digital goods is limited and conditions apply. Check the Venmo rules before selling.
- Dave handles tax and refunds himself. Venmo does not refund seller fees.
- It cannot take payment on the Resonance site.

Sources: [Venmo fees](https://venmo.com/legal/fees), [Venmo business profile fees](https://help.venmo.com/cs/articles/business-profile-transaction-fees-vhel221), [Venmo business profile signup](https://help.venmo.com/cs/articles/how-to-sign-up-for-a-business-profile-vhel163).

## My pick

I would pick the Ko-fi Shop. It is the only free option here that sends the paid ZIP files to the buyer automatically, so Dave does not have to match each payment and email files by hand. It also works for buyers outside the US and lets buyers pick CREW, ARCHITECT or BROADCAST on one page. It costs more per sale than Venmo (5% plus processor fees, against 1.9% + $0.10), and it does not handle sales tax or disputes. Even so, automatic delivery and global buyers matter more at launch, and wholesale orders still use email.
