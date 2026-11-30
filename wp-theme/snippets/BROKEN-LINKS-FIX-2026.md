# Broken links, old Contact, IT URL & SEO cleanup (Nov 2026)

Audit-driven fixes on https://fix4u.co.nz (main site only).

## Redirects (Redirection plugin)

| From | To / status |
|------|-------------|
| `/home/` | `/` (301) |
| `/home/it-instllations/` | `/repair-list/it-installations/` (301) |
| `/home/it-instllations/windows-10-optimisation/` | `/repair-list/it-installations/windows-10-optimisation/` (301) |
| `/it-instllations/` | `/repair-list/it-installations/` (301) |
| `/repair-list/iphone-repair/` | `/repair-list/mobile-phone-repair/` (301) |
| `/iphone-repair/` | `/repair-list/mobile-phone-repair/` (301) |
| `/contact-us-fix4u/` | `/contact-page/` (301) |
| `/contact-us-fix4u/book-repair/` | `/book-repair/` (301) |
| `/contact-us-fix4u/fix4u-locations/` | `/fix4u-locations/` (301) |
| `/contact-us-fix4u/fix4u-support-team/` | `/contact-page/` (301) |
| `/contact-us-2023-fix4u/` | `/contact-page/` (301) |
| `/contact-fix4u-team-for-phone-repair-laptop-repair-and-it-support/` | `/contact-page/` (301) |
| `/contact-fix4u-team-for-phone-repair-laptop-repair-and-it-support-2/` | `/contact-page/` (301) |
| `/fix4u-support-team/` | `/contact-page/` (301) |
| `/repair-list/in-store-repair-support/` | `/contact-page/` (301) |
| `/gp-test-home/` | **410 Gone** |
| `/fix4u-price-list/` | `/book-repair/` (301) |
| `/unlock-your-savings-check-out-our-price-list-and-get-a-quote-today-1174/` | `/book-repair/` (301) |
| `/other-repair/` | `/repair-list/` (301) |
| `/?page_id=38` | `/` (301 regex) |
| `/?page_id=386` | `/` (301 regex) |
| `/my-account/wholesale-mobile-phone-parts/` | `/wholesale-mobile-phone-parts/` (301) |
| `/my-account/fix4u-online-store/` | `/fix4u-online-store/` (301) |
| `/my-account/fix4u-self-check-in/` | `/fix4u-self-check-in/` (301) |
| `/my-account/custom-build-pcs/` | `/custom-build-pcs/` (301) |

## Unpublished (draft) — removed from XML sitemap

- Page 38 `home`
- Page 1082 `iphone-repair` (raw `[vc_row]` shortcodes)
- Page 1763 `fix4u-support-team`
- Page 1766 `contact-us-fix4u` (old Contact)
- Page 287 `in-store-repair-support`
- Page 2431 `gp-test-home`

## Structure / permalink changes

- **Home menu** (item 39) now points at the live front page (2437 `https://fix4u.co.nz/`), not drafted `?page_id=38`.
- **Old Contact** 1766 drafted after children were moved off it:
  - Book Repair 384 → `/book-repair/`
  - Locations 1222 → `/fix4u-locations/`
- **IT Installations** 474 reparented from drafted `/home/` (38) to Repair List (202), slug corrected `it-instllations` → `it-installations`. Live URL: `/repair-list/it-installations/` (child Windows 10 Optimisation follows). Menu item 1034 updated.
- Marketing pages taken out from under private My Account (386) so breadcrumbs no longer emit `?page_id=386` 404s: wholesale, online-store, self-check-in, custom-build-pcs. WooCommerce checkout 385 stays under My Account and is excluded from the XML sitemap.

## Content link fixes

- Header/footer HTML copied into rebuilt pages/posts: `/home/it-instllations/` and `/contact-us-fix4u/book-repair/` rewritten to the new canonical URLs (190 pages/posts).
- Footer widgets: Contact → `/contact-page/`; FAQ → `/about-us/repair-faqs/`; Blogs → `/blogs/`; IT support / logic repair → `/repair-list/…`.
- Generator scripts now emit `https://fix4u.co.nz/book-repair/` so future manuals do not restore the old Contact path.

## SEO (AIOSEO)

- XML sitemap post types: `post`, `page`, `product` only — **attachments removed** (was ~530 media URLs).
- News + video sitemaps **disabled** (they were empty but advertised).
- Checkout page excluded from the sitemap.
- `robots.txt` origin now lists only `sitemap.xml` and `sitemap.rss`. Cloudflare currently caches the old `/robots.txt` (`cf-cache-status: HIT`, ~186-day max-age). Purge **Cloudflare cache for `/robots.txt`** so Google sees the new file; `https://fix4u.co.nz/robots.txt?nocache=1` already shows the corrected version.

## Follow-up for you

1. In **Cloudflare**, purge `/robots.txt` (and optionally a cache-everything HTML purge).
2. In **Google Search Console**, resubmit https://fix4u.co.nz/sitemap.xml
3. Optional: request indexing removal for `/gp-test-home/` (410) and `/contact-us-fix4u/`
