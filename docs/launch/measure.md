# Measure Resonance

This page explains the light Google Analytics setup on the Resonance site.
It uses free Google Analytics 4 (GA4) and one small local loader, `analytics.js`.
The loader adds one Google tag script after the page has loaded.
It does not block the game start and adds no redirect between pages.
Demo links go straight to `play.html`, so the demo has no extra network hop.

## Turn it on and off

The switch is one line at the top of `analytics.js`:

`var GA_MEASUREMENT_ID = "";`

Keep this line empty to leave analytics off.
Put Dave's `G-...` Measurement ID from the existing Google Analytics account between the quotes to switch it on.
To turn it off again, set that one line back to `""` and reload the site.
No Google tag loads and no events are sent while the line is empty.

Read the numbers in Google Analytics at <https://analytics.google.com> in Dave's Resonance property.
Open **Reports -> Engagement -> Events** for event counts, or **Explore** for a free-form table with Event name and Event count.

## Events we track

| Event | Where it fires | What it tells us |
| --- | --- | --- |
| `home_view` | `index.html` loads | People reached the home page. |
| `demo_start` | `play.html` loads | People opened the demo. |
| `demo_finish` | The demo result screen shows | People completed the demo. |
| `daily_band_seen` | The daily mission band enters the screen | People saw the daily starter mission. |
| `share_clicked` | A share button is clicked | People shared or copied a result. |
| `bundle_card_seen` | A bundle card enters the screen | People scrolled to the prices. |
| `order_page_open` | `order.html` loads | People opened the order page. |
| `order_form_submitted` | A valid order form is submitted | People started an order email. |
| `itch_link_clicked` | Any link to `itch.io` is clicked | People clicked a link to itch.io. |

We send no email, name, address, phone number, notes or form text.
We send only the event name and simple game facts such as tier, family, score, rounds and mission result.
The `order_form_submitted` event sends the tier and form name only.
The `share_clicked` event sends the button type only.

## Cookies and privacy

Yes, Google Analytics 4 sets first-party cookies by default.
The cookies are `_ga` and `_ga_<ID>`.
They help separate new and returning visitors.
Google also receives the page URL, referrer, browser and device type, and an approximate location based on IP.
GA4 does not log the IP address.
We turn off Google signals and ad personalization in the tag config.

No personal data is sent.

## First 30 days

Read one week at a time, not one day.
Small daily counts are noisy.

Watch these numbers first:
1. **Home views:** `home_view`. This is the top of the funnel.
2. **Demo start rate:** `demo_start` divided by `home_view`. Aim for 15% or more.
3. **Demo finish rate:** `demo_finish` divided by `demo_start`. See the section below.
4. **Share rate:** `share_clicked` divided by `demo_finish`. Aim for 10% or more.
5. **Bundle reach:** `bundle_card_seen` divided by `home_view`. Aim for 45% or more.
6. **Order open rate:** `order_page_open` divided by `home_view`. Aim for 2% or more.
7. **Order intent rate:** `order_form_submitted` divided by `order_page_open`. Aim for 15% or more.
8. **itch clicks:** `itch_link_clicked`. Watch it when Dave adds the live itch link. Any clicks are useful early.

## What a good week looks like

A good early week has enough traffic to show a trend, not just one click.
With small traffic, wait for 20 or more home views in a week before judging a rate.
Do not judge a demo finish rate from fewer than 10 demo starts.

A good week has:
- The tag active and all key events visible in Google Analytics.
- A demo start rate of 15% or more.
- A demo finish rate of 50% or more.
- At least one share click and at least one order form submission, or a clear reason they are missing.
- More demo finishes than last week, or the same finish rate with more starts.

## Read the demo drop-off

Compare `demo_start` with `demo_finish`.
The demo finish rate is `demo_finish` divided by `demo_start`:

- **50% or more:** healthy. The demo works for most players who open it.
- **30% to 50%:** watch it. Read the first turns and check phone load times.
- **Under 30%:** a warning. Most players leave before the result. Fix the first turn, the load speed, or the promise on the page.

Check these causes:
- **Slow phone load:** filter by Device category = mobile. A lower finish rate on phones points to load or screen problems.
- **Unclear first turn:** if players open the demo but do not finish, the Attune and Play steps may need clearer labels.
- **Wrong promise:** compare the home copy with what the demo asks the player to do.
- **Daily band distraction:** compare `daily_band_seen` with `demo_start`. If many people see the band but few finish, check that the band does not push the game too far down the page.

The demo is short. A low finish rate usually means a problem on the page, not player patience.

## Quick check list

- Confirm `home_view` and `demo_start` both arrive.
- Check `demo_finish` after one full guided run.
- Check `order_form_submitted` after one test order form with test details. Do not use real personal data.
- Confirm no event carries an email, name, address or free text.
