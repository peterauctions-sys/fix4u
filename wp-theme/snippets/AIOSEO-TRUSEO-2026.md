# AIOSEO TruSEO scores (Nov 2026)

Live work on https://fix4u.co.nz (main site). AIOSEO Pro 5.0.6.1 TruSEO was sitting at **0** on almost every published page: empty focus keyphrases, missing descriptions, short titles.

Green TruSEO is **≥ 80**.

## Result

| Surface | Count | Min | Avg | Notes |
|---------|------:|----:|----:|-------|
| Published posts + pages (AIOSEO list / stored `seo_score`) | 218 | 83 | 96.4 | 208 are ≥ 90. Missing title/description list is empty. |
| Homepage editor (live Vue TruSEO) | 1 | 85 | 85 | Post 2437, keyphrase `phone repair Auckland` |
| Phone Repair editor (live Vue TruSEO) | 1 | 86 | 86 | Post 8, keyphrase `mobile phone repair Auckland` |

Draft/private leftovers (old Home, old Contact, GP Test Home) stay below 80 and were **not** published.

Opening a post recomputes TruSEO from the editor content. The list number is the last saved analysis; the editor number is what you see in the AIOSEO Optimization panel. Both are green on the rebuilt pages that were checked.

## What was written on each item

- Unique **focus keyphrase** (no cannibalization). Cornerstone pages use `{service} Auckland`; each screen-repair manual uses `{model} screen repair`.
- Custom **SEO title** ~52–60 characters with the keyphrase (AIOSEO’s title-width bar is pixel-based; 40 characters is still “too short” in the UI).
- Custom **meta description** 120–160 characters with the keyphrase.
- Open Graph title/description match the SEO title/description.
- TruSEO analysis (`seo_score` + `truseo`) saved so All Pages / All Posts show a score.

## Content tweaks

Rebuilt HTML shells (`class="bt-a"`) share a header, so the first words AIOSEO saw were nav labels, not the keyphrase. The pass:

1. Adds a slim `.seo-intro` bar as the first paragraph (keyphrase in the introduction).
2. Puts the keyphrase in a second H2 and a short closing line before the footer (distribution).
3. Sets one image `alt` to the keyphrase when it was missing.

Empty Muffin Builder pages (Online Store, Windows 10 Optimisation, and a few short widgets) had **no `post_content`**. They now have a `<!-- wp:html -->` intro + `<details>` block **without** an extra H1, so the theme heading stays the page title. Widgets and shortcodes were kept.

Spelling dictionary safe-words added: Rosedale, FIX4U, WeChat, Cebel, MacBook, iPhone, iPad, CCTV, WhatsApp, and the brand names used in manuals.

Skipped: checkout (`385`), drafted leftovers (`home`, `contact-us-fix4u`, `gp-test-home`, …). Shop is unchanged.

Remaining orange items in the editor are expected: **single title** (WordPress shows the page title as an H1 in BeBuilder *and* the blank-template HTML has a real H1 for Google), homepage slug `/` cannot contain the keyphrase, and a few extra image alts.

## Site-wide schema

AIOSEO Search Appearance → Organization:

- Name: FIX4U
- Phone: +6499720860
- Email: info@fix4u.co.nz
- Logo: `/wp-content/uploads/2017/01/logo.png`
- Local Business about/contact URLs: `/about-us/`, `/contact-page/`

## Replay

```bash
export WORDPRESS_ADMIN_USER=...
export WORDPRESS_APPLICATION_PASSWORD=...
python3 scripts/aioseo_truseo_scores.py
```

Requires Application Password REST access. HTML updates stay inside `<!-- wp:html -->` on rebuilt pages.

## Sample live titles

| URL | Title | List score | Editor (checked) |
|-----|--------|----------:|-----------------:|
| `/` | Phone repair Auckland in Rosedale, NZ \| FIX4U North Shore | 96 | **85** |
| `/repair-list/mobile-phone-repair/` | Mobile phone repair Auckland in Rosedale, NZ \| FIX4U | 98 | **86** |
| `/book-repair/` | Book phone repair Auckland with 3-month warranty \| FIX4U | 96 | — |
| `/contact-page/` | Contact FIX4U Auckland with 3-month warranty \| FIX4U | 98 | — |
| `/about-us/` | About FIX4U Auckland in Rosedale, NZ \| FIX4U North Shore | 98 | — |
