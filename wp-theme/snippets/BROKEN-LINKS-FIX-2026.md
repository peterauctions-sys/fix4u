# Broken links & old pages cleanup (Nov 2026)

Audit-driven fixes on https://fix4u.co.nz (main site only).

## Redirects (Redirection plugin)

| From | To / status |
|------|-------------|
| `/home/` | `/` (301) |
| `/repair-list/iphone-repair/` | `/repair-list/mobile-phone-repair/` (301) |
| `/iphone-repair/` | `/repair-list/mobile-phone-repair/` (301) |
| `/contact-us-fix4u/fix4u-support-team/` | `/contact-page/` (301) |
| `/fix4u-support-team/` | `/contact-page/` (301) |
| `/repair-list/in-store-repair-support/` | `/contact-page/` (301) |
| `/gp-test-home/` | **410 Gone** |
| `/fix4u-price-list/` | `/contact-us-fix4u/book-repair/` (301) |
| `/unlock-your-savings-check-out-our-price-list-and-get-a-quote-today-1174/` | `/contact-us-fix4u/book-repair/` (301) |
| `/other-repair/` | `/repair-list/` (301) |

## Unpublished (draft) — removed from XML sitemap

- Page 38 `home`
- Page 1082 `iphone-repair` (raw `[vc_row]` shortcodes)
- Page 1763 `fix4u-support-team`
- Page 287 `in-store-repair-support`
- Page 2431 `gp-test-home`

## Content link fixes

- Posts `repairs-made-easy-fix4u-is-the-answer`, `cracked-screen-4-reasons-to-worry`: price-list URLs → book-repair
- Post `phone-repair-warranty`: BeTheme `mfn-page-items` / SEO meta price-list URL → book-repair
- Post `how-to-fix-phone-sound-issues-on-an-iphone-or-android`: `href="info@fix4u.co.nz"` → `mailto:info@fix4u.co.nz`

## Follow-up for you

1. In **Google Search Console**, resubmit https://fix4u.co.nz/page-sitemap.xml
2. Optional: request indexing removal for `/gp-test-home/` (410)
3. Menu still has **IT Installations** → `/home/it-instllations/` (child page under old home; still published). Re-parent later if desired.
