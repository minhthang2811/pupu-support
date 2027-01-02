# Pupu's site

The public web pages for [Pupu](https://minhthang2811.github.io/pupu-support/),
the iPhone day planner that comes with a puppy. The app's own code is in a
private repository.

## Pages

| File | URL | Used by |
|---|---|---|
| `index.html`, `vi/index.html` | `/` and `/vi/` | Marketing URL in App Store Connect |
| `support.md` | `/support` | Support URL, and the app's About page |
| `privacy-policy.md` | `/privacy-policy` | Privacy Policy URL, and the app's About page |
| `card/*.html`, `vi/card/*.html` | `/card/hoian`, `/vi/card/hoian` … | A postcard somebody was sent |

**Never move `/`, `/support` or `/privacy-policy`**: the App Store listing and
every installed copy of the app link to them. Support and the privacy policy
are in English only.

## How it is put together

- GitHub Pages builds `main` with Jekyll. No theme and no plugins; the layouts
  are in `_layouts/`, all styles in `assets/site.css`, the only script in
  `assets/site.js`.
- The words of the home page and the postcard pages are in `_data/en.yml` and
  `_data/vi.yml`. A key in one must be in the other. Vietnamese is in Pupu's
  own voice (nhé, nha, nè), as in the app.
- Pictures, fonts, link previews, `_data/postcards.json` and the files in
  `card/` and `vi/card/` are MADE by `tools/build_assets.py` from the app's
  repository. Don't edit them by hand. The App Store badges are Apple's own
  artwork, unchanged.
- The valley is painted for the visitor's own hour, by the app's rule. Add
  `?hour=22` to see another one.
- `app.provider_token` in `_config.yml` turns on App Store campaign links
  (`site-en`, `site-vi`, `site-end-en`, `card-en`, …), so App Store Connect can
  tell which page people came from.

## Look at it before you push

```bash
gem install jekyll -v 3.10.0 && gem install webrick kramdown-parser-gfm
jekyll serve
```

Then open http://localhost:4000/pupu-support/. Try it at phone width, in both
languages, in dark mode, and tick the three things with a real tap.

## Rules worth keeping

- **No analytics, cookies, embeds or outside fonts.** The privacy policy says
  this site is only hosted by GitHub; anything loaded from elsewhere breaks
  that promise.
- **Apple's [marketing guidelines](https://developer.apple.com/app-store/marketing/guidelines/)**:
  one App Store badge to a page, never redrawn or animated, at least 40 px high;
  no drawn iPhones; "Pupu for iPhone", not "iPhone app Pupu".
- **Say "Pupu day planner", not just "Pupu"**, when telling people what to
  search for. On 31 December 2026 "pupu" alone found the app 15th in the US and
  4th in Vietnam; "pupu day planner" found it first in both.
- Don't add a rating to the structured data unless it is real and shown on the
  page.

## Keeping the privacy policy true

The policy says Pupu talks only to Apple: the user's own iCloud and, from 10.0,
Apple Weather and Apple Maps for a place the user picks. Pupu is a native SwiftUI app with no networking code of its own and no third-party
SDKs, so that holds as long as:

- the only way out is a link the user taps in Pupu's settings → About, which
  Safari opens, or a card they share themselves;
- weather (from 10.0) comes from WeatherKit alone, asked for with a point rounded
  to 0.1°, and the place is never synced or sent anywhere else;
- icon suggestions keep using Apple's on-device Foundation Models and nothing
  that runs in the cloud;
- reminders stay local notifications;
- sync (from 2.6) stays in the user's PRIVATE CloudKit database
  (`iCloud.com.minhthang.pupu`), with the plan in encrypted fields, and the
  only push is CloudKit's silent sync notification.

Because the developer cannot read a user's private CloudKit database, and never
receives the place or the location, App
Store Connect's App Privacy answer stays "Data Not Collected".

If any of that changes, the privacy policy here, the App Review notes and the
App Privacy answers in App Store Connect have to change together.
