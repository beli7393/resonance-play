/* Resonance payment link.
   ONE value for the whole site. index.html and order.html load this file.

   Empty string: Buy buttons and paid-order buttons use the email fallback,
   and order.html shows the order form.

   Set it to your free Ko-fi Shop link, for example
   https://ko-fi.com/yourname/shop
   Buy buttons and order.html paid buttons then open that shop.
   Stripe Payment Links and PayPal links also work.
   Exact click-by-click steps: PAYMENT_STEPS.md

   Do not add a second payment value in index.html or order.html. */
var PAYMENT_URL = "";
