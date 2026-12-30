#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build the 183 exhibition archive detail pages (/archive/{no}.html) and the
/archive listing page from scripts/archive-data.json.

Data source: scripts/archive-data.json (parsed once from
docs/site-upgrade/전시이력.md + docs/site-upgrade/archive/*.md, which are
removed after this content is reflected into the site). Re-run this script
any time archive-data.json changes.

Usage: python3 scripts/build-archive.py
"""
import json, os, re, sys, html, shutil, subprocess, functools

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(REPO, "scripts", "archive-data.json"), encoding="utf-8") as f:
    ENTRIES = json.load(f)

# Exhibition photos (src/alt per photo, keyed by No as a string). Source:
# 973 web-optimized JPEGs (long edge 1000px) in images/archive/{No}/{n}.jpg,
# picked from the operator's Instagram exports by a separate local session.
with open(os.path.join(REPO, "scripts", "archive_photos.json"), encoding="utf-8") as f:
    PHOTOS = json.load(f)

# Exhibition intro text / artist statements pulled verbatim from Instagram
# captions (162 of 183 — the rest keep the short archive-data.json desc only).
# Keyed by No as a string; each item is {"label": "전시 소개"|"작가 노트", "text": ...}
# with "\n\n" paragraph breaks and "\n" in-paragraph line breaks (poem-like
# pieces need the line breaks kept, not collapsed into one line).
with open(os.path.join(REPO, "scripts", "archive_texts.json"), encoding="utf-8") as f:
    TEXTS = json.load(f)


@functools.lru_cache(maxsize=None)
def image_dims(rel_src):
    path = os.path.join(REPO, rel_src.lstrip("/"))
    # ImageMagick if installed, otherwise macOS's built-in sips.
    if shutil.which("identify"):
        out = subprocess.run(
            ["identify", "-format", "%w %h", path], capture_output=True, text=True, check=True
        ).stdout
        w, h = out.split()
    elif shutil.which("sips"):
        out = subprocess.run(
            ["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
            capture_output=True, text=True, check=True,
        ).stdout
        w = re.search(r"pixelWidth: (\d+)", out).group(1)
        h = re.search(r"pixelHeight: (\d+)", out).group(1)
    else:
        sys.exit("이미지 크기를 읽을 도구가 없습니다: ImageMagick(identify) 또는 macOS sips가 필요합니다.")
    return int(w), int(h)

HALL_INFO = {
    "1관": {"href": "/hall1", "label": "뎁센드 갤러리 1관", "address": "서울시 성동구 뚝섬로 9길 11-1"},
    "2관": {"href": "/hall2", "label": "뎁센드 갤러리 2관", "address": "서울시 성동구 광나루로2길 34 보성빌딩 B1"},
}


def parse_period(period):
    s = period.strip()
    m = re.match(r"^(\d{4})\.", s)
    if not m:
        return (None, None)
    year = m.group(1)
    m = re.match(r"^(\d{4})\.(\d{2})\s*\(~(\d{2})\.(\d{2})\)$", s)
    if m:
        y, _mo, em, ed = m.groups()
        return (None, f"{y}-{em}-{ed}")
    m = re.match(r"^(\d{4})\.(\d{2})\s*\(\d+일\)$", s)
    if m:
        y, mo = m.groups()
        return (f"{y}-{mo}", f"{y}-{mo}")
    m = re.match(r"^(\d{4})\.(\d{2})\.(\d{2})[–-]\s*$", s)
    if m:
        y, mo, d = m.groups()
        return (f"{y}-{mo}-{d}", None)
    m = re.match(r"^(\d{4})\.(\d{2})\.(\d{2})[–-](\d{4})\.(\d{2})\.(\d{2})$", s)
    if m:
        y1, m1, d1, y2, m2, d2 = m.groups()
        return (f"{y1}-{m1}-{d1}", f"{y2}-{m2}-{d2}")
    m = re.match(r"^(\d{4})\.(\d{2})\.(\d{2})[–-](\d{2})\.(\d{2})$", s)
    if m:
        y, m1, d1, m2, d2 = m.groups()
        return (f"{y}-{m1}-{d1}", f"{y}-{m2}-{d2}")
    m = re.match(r"^(\d{4})\.(\d{2})[–-](\d{2})$", s)
    if m:
        y, m1, m2 = m.groups()
        return (f"{y}-{m1}", f"{y}-{m2}")
    m = re.match(r"^(\d{4})\.(\d{2})\.(\d{2})$", s)
    if m:
        y, mo, d = m.groups()
        return (f"{y}-{mo}-{d}", f"{y}-{mo}-{d}")
    m = re.match(r"^(\d{4})\.(\d{2})$", s)
    if m:
        y, mo = m.groups()
        return (f"{y}-{mo}", f"{y}-{mo}")
    return (year, year)


def build_photos(no, fallback_alt):
    """Return (feature_html, grid_html, og_image_url, og_image_alt) for an entry's photos.
    No.133 (reel-only) and any other entry with no photos yields empty HTML and the
    site-wide fallback og:image, per the work order."""
    photos = PHOTOS.get(str(no), {}).get("photos", [])
    if not photos:
        return "", "", "https://www.depthend-gallery.com/images/image_02.png", fallback_alt

    feature = photos[0]
    fw, fh = image_dims(feature["src"])
    # The feature image is always shown whole at its native ratio (no cropping);
    # portrait posters only get a narrower frame so they don't become too tall.
    feature_class = "detail-img archive-feature-img portrait" if fw < fh else "detail-img archive-feature-img"
    feature_html = (
        f'    <div class="{feature_class}">'
        f'<img src="{feature["src"]}" alt="{html.escape(feature["alt"], quote=True)}" '
        f'width="{fw}" height="{fh}" loading="eager"></div>\n'
    )

    rest = photos[1:]
    if rest:
        tiles = []
        for p in rest:
            w, h = image_dims(p["src"])
            tiles.append(
                f'      <div><img src="{p["src"]}" alt="{html.escape(p["alt"], quote=True)}" '
                f'width="{w}" height="{h}" loading="lazy"></div>'
            )
        grid_html = '    <div class="archive-photo-grid">\n' + "\n".join(tiles) + "\n    </div>\n"
    else:
        grid_html = ""

    og_image_url = f"https://www.depthend-gallery.com{feature['src']}"
    return feature_html, grid_html, og_image_url, feature["alt"]


def build_text_sections(no):
    """Render the intro-text/artist-statement block(s) for an entry, verbatim
    (no editing or summarizing) — paragraph breaks on "\\n\\n", in-paragraph
    line breaks on "\\n" become <br> (some pieces are poem-like and the line
    breaks are part of the piece). Entries absent from archive_texts.json
    (21 of 183) get nothing here and keep only the existing short desc."""
    items = TEXTS.get(str(no), [])
    if not items:
        return ""
    blocks = []
    for item in items:
        paras = [p for p in item["text"].split("\n\n") if p.strip()]
        paras_html = "\n".join(
            f"      <p>{html.escape(p).replace(chr(10), '<br>')}</p>" for p in paras
        )
        blocks.append(
            f'    <h2 style="font-size:1.1rem;font-weight:800;color:var(--charcoal);margin:0 0 12px;">{html.escape(item["label"])}</h2>\n'
            f'    <div class="archive-text" style="font-size:1rem;line-height:1.7;color:var(--charcoal);font-weight:400;margin-bottom:32px;">\n'
            f"{paras_html}\n"
            f"    </div>"
        )
    return "\n".join(blocks) + "\n"


def insta_url(code):
    if code.startswith("reel/") or code.startswith("share/"):
        return f"https://www.instagram.com/{code}/"
    return f"https://www.instagram.com/p/{code}/"


# ---------------------------------------------------------------
# Extract shared boilerplate (style block, nav, footer+scripts) from the
# current archive.html, so every generated page stays visually consistent
# with the rest of the site without duplicating the CSS by hand here.
# ---------------------------------------------------------------
with open(os.path.join(REPO, "archive.html"), encoding="utf-8") as f:
    base = f.read()

style_start = base.index('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>')
style_end = base.index("</style>") + len("</style>")
STYLE_BLOCK = base[style_start:style_end]

verif_start = style_end
verif_end = base.index("</head>")
VERIFICATION_TAGS = base[verif_start:verif_end].strip()

nav_start = base.index('<nav id="top">')
nav_end = base.index("</nav>") + len("</nav>")
# Pages live under /archive/{no}.html (one path segment deep), so the shared
# nav's logo image reference must be root-relative here, unlike the top-level
# pages where a plain "images/..." relative path already works.
NAV_BLOCK = base[nav_start:nav_end].replace('src="images/', 'src="/images/')

footer_start = base.index("<!-- FOOTER -->")
footer_end = base.index("</body>")
FOOTER_SCRIPT_BLOCK = base[footer_start:footer_end]


def page_template(title, description, canonical_path, og_image_alt, jsonld, h1, body_html,
                   og_image="https://www.depthend-gallery.com/images/image_02.png"):
    og_url = f"https://www.depthend-gallery.com{canonical_path}"
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>

<!-- Primary SEO Meta -->
<meta name="description" content="{description}">
<meta name="author" content="뎁센드 갤러리">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{og_url}">

<!-- Open Graph (SNS 공유 최적화) -->
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:alt" content="{og_image_alt}">
<meta property="og:url" content="{og_url}">
<meta property="og:site_name" content="뎁센드 갤러리">
<meta property="og:locale" content="ko_KR">

<!-- Twitter Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{og_image}">

<!-- JSON-LD 구조화 데이터 -->
<script type="application/ld+json">
{jsonld}
</script>
{STYLE_BLOCK}
{VERIFICATION_TAGS}
</head>
<body>
{NAV_BLOCK}
<div style="padding-top:62px;">
<section style="background:#fff;padding:80px 0;border-top:1px solid #e8e8e8;">
  <div style="max-width:760px;margin:0 auto;padding:0 80px;">
{body_html}
  </div>
</section>
</div>

{FOOTER_SCRIPT_BLOCK}
</body>
</html>
'''


def build_detail_page(e):
    no = e["no"]
    title_raw = e["title"]
    period = e["period"]
    hall = e["hall"]
    artist = e["artist"]
    type_ = e["type"]
    insta = e["insta"]
    desc = e["desc"]

    hall_info = HALL_INFO[hall]
    page_title = f"No.{no} {title_raw} | {period} | 성수 뎁센드 갤러리 {hall}"
    meta_desc = f"{title_raw} ({period}, {hall_info['label']}) - {artist}의 {type_}. " + (desc[:80] + ("…" if len(desc) > 80 else ""))
    meta_desc = html.escape(meta_desc, quote=True)
    title_esc = html.escape(page_title, quote=True)
    title_h1 = html.escape(title_raw)

    start_date, end_date = parse_period(period)
    jsonld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "ExhibitionEvent",
                "name": title_raw,
                "startDate": start_date,
                "endDate": end_date,
                "location": {
                    "@type": "Place",
                    "name": hall_info["label"],
                    "address": {
                        "@type": "PostalAddress",
                        "streetAddress": hall_info["address"],
                        "addressLocality": "성동구",
                        "addressRegion": "서울특별시",
                        "addressCountry": "KR",
                    },
                },
                "performer": artist if artist != "—" else None,
                "description": desc,
                "url": f"https://www.depthend-gallery.com/archive/{no}",
            }
        ],
    }
    # drop None fields
    ev = jsonld_obj["@graph"][0]
    ev_clean = {k: v for k, v in ev.items() if v is not None}
    jsonld_obj["@graph"][0] = ev_clean
    jsonld = json.dumps(jsonld_obj, ensure_ascii=False, indent=2)

    insta_link = insta_url(insta)
    artist_row = f'''      <tr><td>작가·단체</td><td>{html.escape(artist)}</td></tr>
''' if artist != "—" else ""

    desc_html = "\n".join(f"      <p>{html.escape(p)}</p>" for p in desc.split("\n\n") if p.strip())

    fallback_alt = f"뎁센드 갤러리 {hall} 전시 — {title_raw}"
    feature_html, grid_html, og_image, og_image_alt = build_photos(no, fallback_alt)
    text_sections = build_text_sections(no)

    body = f'''    <p style="font-size:0.6rem;letter-spacing:0.3em;color:var(--accent);text-transform:uppercase;margin-bottom:16px;font-weight:600;">No.{no} · {html.escape(hall_info['label'])}</p>
    <h1 style="font-size:1.6rem;font-weight:800;color:var(--charcoal);margin-bottom:24px;line-height:1.4;">{title_h1}</h1>
    <table class="pricing-table" style="margin-bottom:32px;">
      <tr><td>기간</td><td>{html.escape(period)}</td></tr>
      <tr><td>장소</td><td>{html.escape(hall_info['label'])} ({html.escape(hall_info['address'])})</td></tr>
{artist_row}      <tr><td>유형</td><td>{html.escape(type_)}</td></tr>
    </table>
{feature_html}    <div style="font-size:1rem;line-height:1.7;color:var(--charcoal);font-weight:400;margin-bottom:32px;">
{desc_html}
    </div>
{text_sections}{grid_html}    <p style="font-size:0.78rem;margin-bottom:12px;"><a href="{insta_link}" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;text-underline-offset:3px;">인스타그램에서 원문 보기 →</a></p>
    <p style="font-size:0.78rem;color:var(--mid);font-weight:400;">이 전시가 열린 공간 → <a href="{hall_info['href']}" style="color:var(--accent);text-decoration:underline;text-underline-offset:3px;">{html.escape(hall_info['label'])} 대관 안내</a></p>'''

    return page_template(
        title=title_esc,
        description=meta_desc,
        canonical_path=f"/archive/{no}",
        og_image_alt=html.escape(og_image_alt, quote=True),
        jsonld=jsonld,
        h1=title_h1,
        body_html=body,
        og_image=og_image,
    )


def build_recent_cards(hall, count=6):
    """6 most recently HELD (excludes '(예정)' upcoming shows) exhibitions for
    a hall, newest first, as <a class="recent-card"> cards linking to
    /archive/{no}. Falls back to the sitewide og:image when a show has no
    photos (shouldn't happen for real entries, but never crashes on one)."""
    held = [e for e in ENTRIES if e["hall"] == hall and "(예정)" not in e["title"]]
    held.sort(key=lambda e: e["no"], reverse=True)
    cards = []
    for e in held[:count]:
        no = e["no"]
        photos = PHOTOS.get(str(no), {}).get("photos", [])
        if photos:
            src, alt = photos[0]["src"], photos[0]["alt"]
        else:
            src, alt = "/images/image_02.png", f"{e['hall']} {e['title']}"
        cards.append(
            f'      <a class="recent-card" href="/archive/{no}">\n'
            f'        <div class="thumb"><img src="{src}" alt="{html.escape(alt, quote=True)}" loading="lazy" width="400" height="300"></div>\n'
            f'        <p class="title">{html.escape(e["title"])}</p>\n'
            f'        <p class="period">{html.escape(e["period"])}</p>\n'
            f"      </a>"
        )
    return "\n".join(cards)


def update_recent_section(filename, hall):
    path = os.path.join(REPO, filename)
    with open(path, encoding="utf-8") as f:
        content = f.read()
    start_marker = "<!-- RECENT_EXHIBITIONS_START -->"
    end_marker = "<!-- RECENT_EXHIBITIONS_END -->"
    start = content.index(start_marker) + len(start_marker)
    end = content.index(end_marker)
    content = content[:start] + "\n" + build_recent_cards(hall) + "\n" + content[end:]
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def truncate_artist_for_listing(artist, keep=3, max_before_truncate=4):
    """Shorten a long comma-separated artist/participant list for the dense
    archive listing (full list always stays on the detail page). Keeps an
    "institution · " prefix intact (the " · " only ever appears once in the
    data) and truncates just the name list to the first `keep` names + "외
    N명". Short lists, single names, and free-text fields (no commas) pass
    through unchanged; "—" (no artist on record) is dropped entirely."""
    if artist == "—":
        return ""
    prefix = ""
    names_part = artist
    if " · " in artist:
        prefix, names_part = artist.split(" · ", 1)
        prefix += " · "
    names = [n.strip() for n in names_part.split(",")]
    if len(names) > max_before_truncate:
        shown = ", ".join(names[:keep])
        return f"{prefix}{shown} 외 {len(names) - keep}명"
    return artist


def build_archive_rows():
    """All 183 rows for the /archive listing, newest first, generated
    straight from archive-data.json so titles/brackets and the artist line
    can never drift from the detail pages' own data."""
    rows = []
    for e in sorted(ENTRIES, key=lambda e: e["no"], reverse=True):
        artist_line = truncate_artist_for_listing(e["artist"])
        artist_html = (
            f'\n          <span class="archive-row-artist">{html.escape(artist_line)}</span>'
            if artist_line
            else ""
        )
        year = e["period"][:4]
        rows.append(
            f'      <a class="archive-row" href="/archive/{e["no"]}" data-hall="{html.escape(e["hall"], quote=True)}" data-type="{html.escape(e["type"], quote=True)}" data-year="{year}">\n'
            f'        <span class="archive-row-period">{html.escape(e["period"])}</span>\n'
            f'        <span class="archive-row-title-wrap">\n'
            f'          <span class="archive-row-title">{html.escape(e["title"])}</span>{artist_html}\n'
            f"        </span>\n"
            f'        <span class="archive-row-meta">{html.escape(e["hall"])} · {html.escape(e["type"])}</span>\n'
            f"      </a>"
        )
    return "\n".join(rows)


def update_archive_rows():
    path = os.path.join(REPO, "archive.html")
    with open(path, encoding="utf-8") as f:
        content = f.read()
    start_marker = "<!-- ARCHIVE_ROWS_START -->"
    end_marker = "<!-- ARCHIVE_ROWS_END -->"
    start = content.index(start_marker) + len(start_marker)
    end = content.index(end_marker)
    content = content[:start] + "\n" + build_archive_rows() + "\n" + content[end:]
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    out_dir = os.path.join(REPO, "archive")
    os.makedirs(out_dir, exist_ok=True)
    for e in ENTRIES:
        html_out = build_detail_page(e)
        path = os.path.join(out_dir, f"{e['no']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html_out)
    print(f"Generated {len(ENTRIES)} archive detail pages in {out_dir}")

    update_recent_section("hall1.html", "1관")
    update_recent_section("hall2.html", "2관")
    print("Updated '이 공간에서 열린 최근 전시' section in hall1.html / hall2.html")

    update_archive_rows()
    print("Updated /archive listing rows in archive.html")


if __name__ == "__main__":
    main()
