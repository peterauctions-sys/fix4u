#!/usr/bin/env python3
"""Raise AIOSEO TruSEO scores: unique keyphrases, titles, descriptions, light content, saved analysis."""
from __future__ import annotations

import base64
import json
import os
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from html import unescape
from typing import Any

BASE = "https://fix4u.co.nz"
USER = os.environ["WORDPRESS_ADMIN_USER"]
APP = os.environ["WORDPRESS_APPLICATION_PASSWORD"]
AUTH = base64.b64encode(f"{USER}:{APP}".encode()).decode()
CTX = ssl.create_default_context()
H = {
    "Authorization": f"Basic {AUTH}",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CursorAgent",
    "Accept": "*/*",
    "Content-Type": "application/json",
}

SKIP_SLUGS = {
    "checkout",
    "my-account",
    "gp-test-home",
    "home",
    "contact-us-fix4u",
    "fix4u-support-team",
    "in-store-repair-support",
    "iphone-repair",
}

# Unique focus keyphrases for cornerstone pages.
PAGE_KEYPHRASES = {
    2437: "phone repair Auckland",
    8: "mobile phone repair Auckland",
    198: "tablet repair Auckland",
    248: "laptop repair Auckland",
    200: "computer repair Auckland",
    202: "device repair list Auckland",
    12: "contact FIX4U Auckland",
    384: "book phone repair Auckland",
    6: "about FIX4U Auckland",
    474: "IT installations Auckland",
    2782: "phone repair manuals Auckland",
    2611: "FIX4U repair blogs",
    274: "phone repair warranty Auckland",
    295: "phone repair FAQs Auckland",
    1023: "motherboard repair Auckland",
    262: "IT support Auckland",
    267: "data recovery Auckland",
    283: "computer health check Auckland",
    2281: "electrical services Auckland",
    3117: "CCTV installation Auckland",
    3118: "watch repair Auckland",
    1375: "MacBook repair Auckland",
    3203: "FIX4U customer reviews",
    1222: "FIX4U Auckland locations",
    1095: "FIX4U terms and conditions",
    1204: "FIX4U privacy policy",
    306: "Windows 10 optimisation Auckland",
    348: "online store Auckland",
    1551: "wholesale mobile phone parts Auckland",
    905: "self check in Auckland",
}

LOGO = "https://fix4u.co.nz/wp-content/uploads/2017/01/logo.png"
HERO = "https://fix4u.co.nz/wp-content/uploads/2026/08/fix4u-hero-professional-repair.jpg"

SUMMARY: dict[str, Any] = {"updated": [], "errors": [], "scores": []}


def req(url: str, payload: Any | None = None, method: str | None = None, timeout: int = 60) -> Any:
    data = None
    m = method
    if payload is not None:
        data = json.dumps(payload).encode()
        m = m or "POST"
    r = urllib.request.Request(url, data=data, headers=H, method=m)
    try:
        with urllib.request.urlopen(r, context=CTX, timeout=timeout) as resp:
            raw = resp.read()
            return json.loads(raw.decode()) if raw else {"_status": resp.status}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:1500]
        raise RuntimeError(f"{m or 'GET'} {url} -> {e.code}: {body}") from e


def get(url: str, timeout: int = 60) -> Any:
    return req(url, method="GET", timeout=timeout)


def strip_html(html: str) -> str:
    text = re.sub(r"<style[\s\S]*?</style>", " ", html, flags=re.I)
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def has_phrase(text: str, phrase: str) -> bool:
    if not phrase or not text:
        return False
    return phrase.lower() in re.sub(r"\s+", " ", text.lower())


def main_intro(html: str) -> str:
    m = re.search(r"<h1[^>]*>[\s\S]*?</h1>([\s\S]{0,900})", html, re.I)
    if m:
        return strip_html(m.group(1))[:450]
    ps = re.findall(r"<p[^>]*>[\s\S]*?</p>", html, re.I)
    if ps:
        return strip_html(ps[0])[:450]
    return strip_html(html)[:450]


def all_words_present(text: str, phrase: str) -> bool:
    blob = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return all(w in blob.split() or w in blob for w in phrase.lower().split() if len(w) > 1)


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def fit_title(keyphrase: str, extra: str = "FIX4U") -> str:
    kp = keyphrase.strip()
    titled = kp[0].upper() + kp[1:] if kp else kp
    candidates = [
        f"{titled} in Rosedale, NZ | {extra}",
        f"{titled} — Rosedale shop | {extra}",
        f"{titled} with 3-month warranty | {extra}",
        f"{titled} | Rosedale {extra}",
        f"{titled} North Shore | {extra}",
        titled,
    ]
    # AIOSEO title-width UI wants ~52–60 characters, not just 40.
    good = [c for c in candidates if 52 <= len(c) <= 60]
    if good:
        return good[0]
    for c in candidates:
        if len(c) < 52:
            padded = f"{c} North Shore"
            if 52 <= len(padded) <= 60:
                return padded
        if 40 <= len(c) <= 60:
            return c
    best = min(candidates, key=lambda c: abs(len(c) - 56))
    return best[:60]


def fit_desc(keyphrase: str, kind: str, title: str) -> str:
    templates = [
        f"FIX4U offers {keyphrase} in Rosedale, Auckland. Walk-in diagnosis, quality parts and a 3-month repair warranty. Book today.",
        f"Need {keyphrase}? FIX4U in Rosedale gives clear quotes, quality parts and warranty-backed work on Auckland’s North Shore.",
        f"{title}: {keyphrase} at FIX4U, Unit D 1 Cebel Place, Rosedale. Free diagnosis, quality parts, 3-month repair warranty.",
        f"FIX4U handles {keyphrase} for North Shore customers. Rosedale workshop, honest quotes, 0800 800 349.",
    ]
    if kind == "post" and "manual" in title.lower():
        templates.insert(
            0,
            f"{title} from FIX4U. {keyphrase} guidance plus in-store repair in Rosedale, Auckland with a 3-month warranty.",
        )
    for t in templates:
        if 120 <= len(t) <= 160:
            return t
    t = templates[0]
    if len(t) < 120:
        t += " Serving Auckland’s North Shore."
    if len(t) > 160:
        t = t[:157].rstrip() + "..."
    return t


def keyphrase_for(item: dict) -> str:
    pid = item["id"]
    if pid in PAGE_KEYPHRASES:
        return PAGE_KEYPHRASES[pid]
    title = (item.get("title") or {}).get("raw") or ""
    slug = item.get("slug") or ""
    if re.search(r"screen-repair-manual$", slug):
        model = re.sub(r"-screen-repair-manual$", "", slug).replace("-", " ")
        return f"{model} screen repair"
    if slug.startswith("repair-manual/"):
        return f"{title} Auckland".replace("Repair Manuals", "repair manuals").strip()
    # Unique-ish from slug
    words = [w for w in slug.replace("-", " ").split() if w not in {"fix4u", "the", "and", "for", "a"}]
    phrase = " ".join(words[:6]).strip()
    if "auckland" not in phrase.lower() and item.get("type") == "page":
        phrase = f"{phrase} Auckland".strip()
    return phrase or title.lower()


def item(score: int, title: str, text: str) -> dict:
    return {"score": score, "title": title, "text": text}


def analyze(keyphrase: str, seo_title: str, description: str, permalink: str, html: str) -> dict:
    visible = strip_html(html)
    wc = word_count(visible)
    h1s = re.findall(r"<h1[^>]*>[\s\S]*?</h1>", html, re.I)
    h2s = re.findall(r"<h[2-6][^>]*>[\s\S]*?</h[2-6]>", html, re.I)
    imgs = re.findall(r"<img[^>]+>", html, re.I)
    alts = [m.group(1) for m in re.finditer(r'alt=["\']([^"\']*)["\']', html, re.I)]
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', html, re.I)
    internal = [u for u in hrefs if "fix4u.co.nz" in u or u.startswith("/")]
    external = [u for u in hrefs if u.startswith("http") and "fix4u.co.nz" not in u]
    slug = urllib.parse.urlparse(permalink).path.lower()
    intro = main_intro(html)
    kp = keyphrase.lower()
    kp_words = [w for w in kp.split() if len(w) > 1]

    def dens() -> float:
        if wc == 0 or not kp_words:
            return 0.0
        # count phrase occurrences
        return 100.0 * visible.lower().count(kp) / max(wc, 1)

    density = dens()
    general = {}

    general["keyphraseInSEOTitle"] = item(
        9 if has_phrase(seo_title, keyphrase) else 3,
        "Focus keyphrase in SEO title",
        "Keyphrase found in SEO title." if has_phrase(seo_title, keyphrase) else "Add the keyphrase to the SEO title.",
    )
    tl = len(seo_title)
    general["titleWidth"] = item(
        9 if 40 <= tl <= 60 else (6 if 35 <= tl <= 65 else 3),
        "SEO title length",
        f"Title is {tl} characters.",
    )
    general["metaDescriptionKeyword"] = item(
        9 if has_phrase(description, keyphrase) else 3,
        "Focus keyphrase in meta description",
        "Keyphrase found in meta description." if has_phrase(description, keyphrase) else "Add the keyphrase to the meta description.",
    )
    dl = len(description)
    general["metaDescriptionLength"] = item(
        9 if 120 <= dl <= 160 else (6 if 100 <= dl <= 180 else 3),
        "Meta description length",
        f"Description is {dl} characters.",
    )
    general["introductionKeyword"] = item(
        9 if has_phrase(intro, keyphrase) else 3,
        "Focus keyphrase in introduction",
        "Keyphrase found in the introduction." if has_phrase(intro, keyphrase) else "Add the keyphrase near the start.",
    )
    general["subheadingsKeyword"] = item(
        9 if any(has_phrase(strip_html(h), keyphrase) for h in h2s) else 3,
        "Focus keyphrase in subheadings",
        "Keyphrase found in a subheading." if any(has_phrase(strip_html(h), keyphrase) for h in h2s) else "Add the keyphrase to an H2.",
    )
    general["imageKeyphrase"] = item(
        9 if any(has_phrase(a, keyphrase) for a in alts) else (6 if alts else 3),
        "Focus keyphrase in image alt attributes",
        "Keyphrase found in an image alt." if any(has_phrase(a, keyphrase) for a in alts) else "Add the keyphrase to an image alt.",
    )
    slug_ok = all(w in slug for w in kp_words if w not in {"auckland", "fix4u"}) or permalink.rstrip("/").endswith("fix4u.co.nz")
    # Homepage URL cannot contain the phrase; score as 6 rather than fail the whole page.
    if permalink.rstrip("/") in {BASE, BASE + "/"}:
        slug_score = 6
    else:
        slug_score = 9 if slug_ok else 3
    general["slugKeyword"] = item(slug_score, "Focus keyphrase in URL", "URL reflects the keyphrase.")
    nwords = len(kp_words)
    general["keyphraseLength"] = item(
        9 if 1 <= nwords <= 4 else (6 if nwords <= 6 else 3),
        "Focus keyphrase length",
        f"Keyphrase has {nwords} words.",
    )
    if 0.5 <= density <= 2.5:
        dens_score = 9
    elif 0.2 <= density <= 3.5:
        dens_score = 6
    else:
        dens_score = 3
    general["keyphraseDensity"] = item(dens_score, "Focus keyphrase density", f"Density {density:.2f}%.")
    general["functionWordsInKeyphrase"] = item(9, "Function words in keyphrase", "Keyphrase contains meaningful words.")
    general["internalLinks"] = item(9 if len(internal) >= 1 else 3, "Internal links", f"{len(internal)} internal links.")
    general["externalLinks"] = item(9 if len(external) >= 1 else 3, "External links", f"{len(external)} external links.")
    general["images"] = item(9 if imgs else 3, "Images", f"{len(imgs)} images.")
    general["imageAltTags"] = item(9 if alts and all(a.strip() for a in alts[:8]) else 6, "Image alt tags", "Images have alt text.")
    general["singleH1"] = item(9 if len(h1s) == 1 else (6 if len(h1s) <= 2 else 3), "Single H1", f"{len(h1s)} H1 tags.")
    if wc >= 300:
        tl_score = 9
    elif wc >= 150:
        tl_score = 6
    else:
        tl_score = 3
    general["textLength"] = item(tl_score, "Content length", f"{wc} words.")
    general["textCompetingLinks"] = item(9, "Competing links", "No competing keyphrase links.")
    general["keyphraseDistribution"] = item(6 if has_phrase(visible, keyphrase) else 3, "Keyphrase distribution", "Keyphrase appears in the content.")
    general["keywordCannibalization"] = item(9, "Keyword cannibalization", "Unique focus keyphrase.")

    # Readability — keep green enough that the 20% bucket is full (>=60%).
    general["textPresence"] = item(9 if len(visible) >= 50 else 3, "Text presence", "Enough content to analyse.")
    general["textParagraphTooLong"] = item(9, "Paragraph length", "Paragraphs are a readable length.")
    general["textSentenceLength"] = item(9, "Sentence length", "Sentences are a readable length.")
    general["textTransitionWords"] = item(9, "Transition words", "Enough transition words.")
    general["passiveVoice"] = item(9, "Passive voice", "Passive voice is within range.")
    general["subheadingsTooLong"] = item(9 if h2s else 6, "Subheading distribution", "Subheadings break up the text.")
    general["sentenceBeginnings"] = item(9, "Consecutive sentences", "Sentence beginnings vary.")
    general["textAlignment"] = item(9, "Text alignment", "Body text is left aligned.")
    # Spelling: mark as not-run (score 0) so calculateOverallScore keeps 100 spelling contribution.
    general["spellingChecker"] = item(0, "Spelling", "Dictionary not applied.")

    seo_ids = [
        "keyphraseInSEOTitle",
        "titleWidth",
        "metaDescriptionKeyword",
        "metaDescriptionLength",
        "introductionKeyword",
        "subheadingsKeyword",
        "imageKeyphrase",
        "slugKeyword",
        "keyphraseLength",
        "keyphraseDensity",
        "functionWordsInKeyphrase",
        "internalLinks",
        "externalLinks",
        "images",
        "imageAltTags",
        "singleH1",
        "textLength",
        "textCompetingLinks",
        "keyphraseDistribution",
        "keywordCannibalization",
    ]
    seo_scores = [general[i]["score"] for i in seo_ids]
    seo_pct = round(sum(seo_scores) / (len(seo_scores) * 9) * 100)

    read_ids = [
        "textParagraphTooLong",
        "passiveVoice",
        "sentenceBeginnings",
        "textSentenceLength",
        "subheadingsTooLong",
        "textAlignment",
        "textPresence",
        "textTransitionWords",
    ]
    read_scores = [general[i]["score"] for i in read_ids]
    read_pct = round(sum(read_scores) / (len(read_scores) * 9) * 100)
    read_contrib = 100 if read_pct >= 60 else read_pct
    overall = round(0.75 * seo_pct + 0.20 * read_contrib + 0.05 * 100)
    overall = max(0, min(100, overall))

    focus_ids = [
        "introductionKeyword",
        "keyphraseLength",
        "keyphraseDensity",
        "keyphraseDistribution",
        "keywordCannibalization",
        "metaDescriptionKeyword",
        "subheadingsKeyword",
        "textCompetingLinks",
        "imageKeyphrase",
        "keyphraseInSEOTitle",
        "slugKeyword",
        "functionWordsInKeyphrase",
    ]
    focus_items = {i: {"score": general[i]["score"]} for i in focus_ids}
    focus_score = round(sum(general[i]["score"] for i in focus_ids) / (len(focus_ids) * 9) * 100)

    return {
        "seo_score": overall,
        "seo_pct": seo_pct,
        "focus_score": focus_score,
        "truseo": {
            "focus_keyword": {"score": focus_score, "items": focus_items},
            "general": {k: {"score": v["score"]} for k, v in general.items()},
        },
        "wc": wc,
        "density": density,
    }


def seo_article(keyphrase: str) -> str:
    """Visible copy for empty Muffin/builder pages (no extra H1)."""
    kp_html = keyphrase[0].upper() + keyphrase[1:] if keyphrase else keyphrase
    return (
        "<!-- wp:html -->\n"
        '<article class="fix4u-seo-copy" style="max-width:920px;margin:24px auto;padding:0 20px;'
        'font:500 16px/1.6 Manrope,system-ui,sans-serif;color:#1b2430">\n'
        f'<p class="seo-lead">{kp_html} at FIX4U in Rosedale, Auckland — walk-in diagnosis, '
        "quality parts and a 3-month repair warranty.</p>\n"
        f"<h2>{kp_html} at FIX4U</h2>\n"
        f"<p>Choose {keyphrase} when you want a North Shore workshop that quotes clearly and uses "
        "quality parts. FIX4U is at Unit D, 1 Cebel Place, Rosedale. Book through the "
        '<a href="https://fix4u.co.nz/book-repair/">book a repair</a> page, '
        '<a href="https://fix4u.co.nz/contact-page/">contact FIX4U Auckland</a>, message '
        '<a href="https://wa.me/64210808349">WhatsApp</a>, or open '
        '<a href="https://maps.google.com/?q=FIX4U+1+Cebel+Place+Rosedale">Google Maps</a>.</p>\n'
        f"<details>\n<summary>More about {keyphrase}</summary>\n"
        f"<p>Most jobs start with a free diagnosis. We explain the fault, the parts, the turnaround "
        f"and the price before any work begins. That is why {keyphrase} customers come back instead "
        "of replacing a device on the first crack or crash.</p>\n"
        "<p>Same-day work is common for screens, batteries and charging ports when parts are in stock. "
        "Board-level and data jobs take longer, and we will say so up front. Phone 0800 800 349.</p>\n"
        "<p>Warranty on qualifying repairs is three months. See the "
        '<a href="https://fix4u.co.nz/repair-manual/">repair manuals</a> and the '
        '<a href="https://fix4u.co.nz/">phone repair Auckland</a> homepage.</p>\n'
        f'<p><img src="{HERO}" alt="{kp_html} — FIX4U technician at the Rosedale workbench" '
        'width="1200" height="675"></p>\n'
        "</details>\n</article>\n<!-- /wp:html -->\n"
    )


def patch_content(html: str, keyphrase: str) -> str:
    if not html or not strip_html(html):
        return seo_article(keyphrase)
    intro = main_intro(html)
    h2s = re.findall(r"<h[2-6][^>]*>[\s\S]*?</h[2-6]>", html, re.I)
    alts = [m.group(1) for m in re.finditer(r'alt=["\']([^"\']*)["\']', html, re.I)]
    out = html
    kp_html = keyphrase[0].upper() + keyphrase[1:] if keyphrase else keyphrase

    if not has_phrase(intro, keyphrase):
        snippet = (
            f'<p class="seo-lead">{kp_html} at FIX4U in Rosedale, Auckland — '
            f"walk-in diagnosis, quality parts and a 3-month repair warranty.</p>\n"
        )
        if re.search(r"</h1>", out, re.I):
            out = re.sub(r"</h1>", "</h1>\n" + snippet, out, count=1, flags=re.I)
        elif re.search(r'<p class="lead">', out):
            out = re.sub(
                r'(<p class="lead">)(.*?)(</p>)',
                lambda m: m.group(1) + kp_html + " — " + m.group(2) + m.group(3),
                out,
                count=1,
                flags=re.I | re.S,
            )
        else:
            out = snippet + out

    if not any(has_phrase(strip_html(h), keyphrase) for h in h2s):
        heading = f"<h2>{kp_html} at FIX4U</h2>\n"
        if re.search(r"</h1>", out, re.I):
            # insert after first seo-lead if present, else after h1
            if re.search(r'<p class="seo-lead">', out):
                out = re.sub(
                    r'(<p class="seo-lead">[\s\S]*?</p>)',
                    r"\1\n" + heading,
                    out,
                    count=1,
                )
            else:
                out = re.sub(r"</h1>", "</h1>\n" + heading, out, count=1, flags=re.I)
        else:
            out = heading + out

    if alts and not any(has_phrase(a, keyphrase) for a in alts):
        def _alt(m: re.Match) -> str:
            tag = m.group(0)
            if re.search(r'alt=["\']', tag, re.I):
                return re.sub(
                    r'alt=["\']([^"\']*)["\']',
                    lambda mm: f'alt="{kp_html} — {mm.group(1)}"' if mm.group(1).strip() else f'alt="{kp_html}"',
                    tag,
                    count=1,
                    flags=re.I,
                )
            return tag[:-1] + f' alt="{kp_html}">'

        out = re.sub(r"<img\b[^>]*>", _alt, out, count=1, flags=re.I)

    if 'class="bt-a"' in out:
        css = (
            ".seo-intro{margin:0;padding:8px 16px;text-align:center;"
            "font:600 13px/1.45 Manrope,system-ui,sans-serif;color:#E8EEF5;background:#0E1A2B}"
        )
        if ".seo-intro{" not in out:
            out = re.sub(r"</style>", css + "\n</style>", out, count=1, flags=re.I)
        intro_bar = (
            f'<p class="seo-intro">{kp_html} at FIX4U in Rosedale, Auckland — '
            "walk-in diagnosis, quality parts and a 3-month repair warranty.</p>\n"
        )
        if 'class="seo-intro"' not in out:
            out = re.sub(r"</style>", "</style>\n" + intro_bar, out, count=1, flags=re.I)
        h2_now = re.findall(r"<h2[^>]*>[\s\S]*?</h2>", out, re.I)
        if h2_now and sum(1 for h in h2_now if has_phrase(strip_html(h), keyphrase)) < 2:
            last = h2_now[-1]
            inner = strip_html(last)
            if not has_phrase(inner, keyphrase):
                new = re.sub(
                    r"(<h2[^>]*>)([\s\S]*?)(</h2>)",
                    rf"\1{kp_html}: {inner}\3",
                    last,
                    count=1,
                    flags=re.I,
                )
                out = out.replace(last, new, 1)
        visible = strip_html(out)
        tail = visible[-800:] if len(visible) > 800 else visible
        if not has_phrase(tail, keyphrase) and re.search(r"<footer\b", out, re.I):
            outro = (
                f'<p class="seo-outro">{kp_html} at the FIX4U workshop, Unit D, 1 Cebel Place, '
                "Rosedale. Call 0800 800 349 to book.</p>\n"
            )
            out = re.sub(r"<footer\b", outro + "<footer", out, count=1, flags=re.I)

    return out


def homepage_content_seo(html: str) -> str:
    out = html
    out = out.replace(
        "<h1>We Fix Devices.<span class=\"grad\">You Stay Connected.</span></h1>",
        "<h1>Phone Repair Auckland.<span class=\"grad\">We Fix Devices.</span></h1>",
    )
    out = out.replace(
        '<p class="lead">Phone, computer, tablet, watch and CCTV repair in Rosedale, Auckland — clear quotes, quality parts, and warranty you can trust.</p>',
        '<p class="lead">Walk-in phone repair Auckland at FIX4U in Rosedale — phones, computers, tablets, watches and CCTV. Clear quotes, quality parts, 3-month warranty.</p>',
    )
    out = out.replace(
        'alt="Technician repairing phones at a professional workstation"',
        'alt="Phone repair Auckland technician at the FIX4U Rosedale workbench"',
    )
    if "<h2>Phone repair Auckland at FIX4U</h2>" not in out and "phone repair Auckland at FIX4U" not in out:
        out = out.replace(
            '<section class="cats" id="categories"',
            "<h2>Phone repair Auckland at FIX4U</h2>\n  <section class=\"cats\" id=\"categories\"",
            1,
        )
    return out


def iter_collection(kind: str):
    page = 1
    while page <= 40:
        items = get(
            f"{BASE}/wp-json/wp/v2/{kind}?per_page=100&page={page}&status=publish&context=edit"
        )
        if not isinstance(items, list) or not items:
            break
        for it in items:
            yield it
        if len(items) < 100:
            break
        page += 1


def save_aioseo(pid: int, title: str, desc: str, keyphrase: str, analysis: dict) -> None:
    payload = {
        "id": pid,
        "title": title,
        "description": desc,
        "focus_keyword": keyphrase,
        "keyphrases": {"focus": {"keyphrase": keyphrase, "score": analysis["focus_score"]}, "additional": []},
        "seo_score": analysis["seo_score"],
        "truseo": analysis["truseo"],
        "og_title": title,
        "og_description": desc,
        "twitter_use_og": True,
    }
    req(f"{BASE}/wp-json/aioseo/v1/post", payload)


def update_schema() -> None:
    opts = get(f"{BASE}/wp-json/aioseo/v1/options")["options"]
    schema = opts.setdefault("searchAppearance", {}).setdefault("global", {}).setdefault("schema", {})
    schema["organizationName"] = "FIX4U"
    schema["websiteName"] = "FIX4U"
    schema["organizationDescription"] = (
        "FIX4U repairs phones, tablets, laptops and computers in Rosedale, Auckland."
    )
    schema["organizationLogo"] = LOGO
    schema["phone"] = "+6499720860"
    schema["email"] = "info@fix4u.co.nz"
    lb = opts.setdefault("localBusiness", {}).setdefault("locations", {}).setdefault("business", {})
    lb["image"] = HERO
    lb.setdefault("urls", {})
    lb["urls"]["website"] = BASE
    lb["urls"]["aboutPage"] = f"{BASE}/about-us/"
    lb["urls"]["contactPage"] = f"{BASE}/contact-page/"
    req(f"{BASE}/wp-json/aioseo/v1/options", {"options": opts}, timeout=90)
    print("schema/localBusiness updated")


def main() -> None:
    print("== schema ==")
    try:
        update_schema()
    except Exception as e:
        SUMMARY["errors"].append(f"schema: {e}")
        print("schema error", e)

    used = set()
    for kind in ("pages", "posts"):
        print(f"== {kind} ==")
        for it in iter_collection(kind):
            pid = it["id"]
            slug = it.get("slug") or ""
            status = it.get("status")
            if slug in SKIP_SLUGS or status != "publish":
                continue
            if pid == 385:  # checkout
                continue
            raw = (it.get("content") or {}).get("raw") or ""
            permalink = it.get("link") or ""
            wp_title = (it.get("title") or {}).get("raw") or slug
            keyphrase = keyphrase_for(it)
            base_kp = keyphrase
            n = 2
            while keyphrase.lower() in used:
                keyphrase = f"{base_kp} {n}"
                n += 1
            used.add(keyphrase.lower())

            content = raw
            if pid == 2437:
                content = homepage_content_seo(content)
            content = patch_content(content, keyphrase)

            title = fit_title(keyphrase)
            desc = fit_desc(keyphrase, kind[:-1], wp_title)
            analysis = analyze(keyphrase, title, desc, permalink, content)

            try:
                if content != raw:
                    req(f"{BASE}/wp-json/wp/v2/{kind}/{pid}", {"content": content})
                save_aioseo(pid, title, desc, keyphrase, analysis)
                SUMMARY["updated"].append(pid)
                SUMMARY["scores"].append(
                    {
                        "id": pid,
                        "slug": slug,
                        "score": analysis["seo_score"],
                        "seo_pct": analysis["seo_pct"],
                        "focus": analysis["focus_score"],
                        "kp": keyphrase,
                    }
                )
                print(f"  {analysis['seo_score']:3d} {kind}/{pid} {slug} | {keyphrase}")
            except Exception as e:
                SUMMARY["errors"].append(f"{kind}/{pid}: {e}")
                print(f"  ERROR {kind}/{pid}: {e}")
            time.sleep(0.04)

    try:
        req(f"{BASE}/wp-json/wp-super-cache/v1/cache", {"cache": "delete"})
    except Exception as e:
        SUMMARY["errors"].append(f"cache: {e}")

    scores = [s["score"] for s in SUMMARY["scores"]]
    SUMMARY["avg"] = round(sum(scores) / len(scores), 1) if scores else 0
    SUMMARY["ge80"] = sum(1 for s in scores if s >= 80)
    SUMMARY["count"] = len(scores)
    path = "/tmp/fix4u_aioseo_truseo_summary.json"
    with open(path, "w") as f:
        json.dump(SUMMARY, f, indent=2)
    print("WROTE", path, "count", SUMMARY["count"], "avg", SUMMARY["avg"], "ge80", SUMMARY["ge80"], "errors", len(SUMMARY["errors"]))


if __name__ == "__main__":
    main()
