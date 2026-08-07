#!/usr/bin/env python3
"""
Generate one real page per view from src/site.html.

The site was a single-page app: nine views swapped by showPage() behind one
URL. Search engines could index exactly one page, and nobody could link to
Athletes or Events directly. This splits it into nine static pages, each with
its own address, title, description, canonical and Open Graph tags.

Static files, not History-API routing, because the host has no rewrite rules —
a pushState URL would 404 on refresh or on a shared link. Real files work on
any static host, including GitHub Pages, with no configuration.

Usage:  python3 build.py
Edit:   src/site.html  (the generated files carry a banner saying so)
"""

import os
import re
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src', 'site.html')
ORIGIN = 'https://worldtaekwondojamaica.com'

# slug -> (url path, nav id, <title>, meta description)
PAGES = {
    'home': ('', 'home',
             "World Taekwondo Jamaica | National Taekwondo Federation",
             "World Taekwondo Jamaica (WTJ) is Jamaica's Member National Association under "
             "World Taekwondo. Find registered schools, national athletes, events and membership."),
    'about': ('about/', 'about',
              "About Us | World Taekwondo Jamaica",
              "Who we are: Jamaica's Member National Association under World Taekwondo, "
              "affiliated with the Jamaica Olympic Association and Kukkiwon-certified."),
    'executive': ('executive/', 'executive',
                  "Executive Committee | World Taekwondo Jamaica",
                  "The leadership of World Taekwondo Jamaica — the executive committee "
                  "responsible for governing taekwondo nationally across Jamaica."),
    'athletes': ('athletes/', 'athletes',
                 "National Athletes | World Taekwondo Jamaica",
                 "Team Jamaica: the athletes who compete for Jamaica at regional and "
                 "international taekwondo championships, and the coaching staff behind them."),
    'schools': ('schools/', 'schools',
                "Registered Schools & Clubs | World Taekwondo Jamaica",
                "Every WTJ-affiliated school teaches Kukkiwon-certified instruction. "
                "Find a registered taekwondo school or club near you in Jamaica."),
    'events': ('events/', 'events',
               "Events & Competitions | World Taekwondo Jamaica",
               "Jamaica's international taekwondo competition calendar — the Youth Olympic "
               "Games, the CAC Games, Pan American Games and the road to Los Angeles 2028."),
    'news': ('news/', 'news',
             "News & Updates | World Taekwondo Jamaica",
             "Latest news from World Taekwondo Jamaica: competition results, athlete "
             "progress, national recognition and federation announcements."),
    'membership': ('membership/', 'membership',
                   "Membership & Registration | World Taekwondo Jamaica",
                   "Join World Taekwondo Jamaica. How to register a school, affiliate a club, "
                   "or become a member of Jamaica's national taekwondo federation."),
    'contact': ('contact/', 'contact',
                "Contact Us | World Taekwondo Jamaica",
                "Get in touch with World Taekwondo Jamaica. We respond to all inquiries "
                "within 2 business days — schools, athletes, competition and media."),
}

ORDER = list(PAGES)


def grab(pattern, text, flags=re.S):
    m = re.search(pattern, text, flags)
    if not m:
        raise SystemExit(f'build: could not find {pattern[:60]}')
    return m


def main():
    src = open(SRC, encoding='utf-8').read()

    # ---- split the source into reusable parts -------------------------------
    css = grab(r'<style>(.*?)</style>', src).group(1)
    js = re.findall(r'<script>(.*?)</script>', src, re.S)[-1]
    sprite = grab(r'(<svg xmlns="http://www\.w3\.org/2000/svg" style="display:none".*?</svg>)', src).group(1)
    nav = grab(r'(<nav id="main-nav".*?</nav>\s*<nav class="mobile-menu".*?</nav>)', src).group(1)
    footer = grab(r'(<footer.*?</footer>)', src).group(1)

    # Slice between view boundaries rather than pattern-matching each block:
    # the views are 80-200 lines of arbitrary nested markup.
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'<div id="page-([a-z]+)" class="page', src)]
    end_of_last = src.index('</main>')
    bodies = {}
    for i, (pos, slug) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else end_of_last
        block = src[pos:stop]
        block = block[block.index('>') + 1:]            # drop the opening <div ...>
        block = block[:block.rindex('</div>')]          # drop its matching close
        if slug == 'home':                              # footer lives inside the home view
            block = block.replace(footer, '')
        bodies[slug] = block.strip()
    missing = set(ORDER) - set(bodies)
    if missing:
        raise SystemExit(f'build: no markup found for {sorted(missing)}')

    # ---- shared assets ------------------------------------------------------
    write(os.path.join(ROOT, 'styles.css'), css.strip() + '\n')
    write(os.path.join(ROOT, 'app.js'), rewrite_js(js).strip() + '\n')

    # ---- one page per view --------------------------------------------------
    for slug in ORDER:
        path, nav_id, title, desc = PAGES[slug]
        out = os.path.join(ROOT, path, 'index.html') if path else os.path.join(ROOT, 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        write(out, render(slug, path, nav_id, title, desc, nav, footer, sprite, bodies[slug]))

    write(os.path.join(ROOT, 'sitemap.xml'), sitemap())
    print(f'built {len(ORDER)} pages + styles.css + app.js + sitemap.xml')


def write(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'  {os.path.relpath(path, ROOT):28} {len(text.encode()):>8,} bytes')


def rewrite_js(js):
    """The router is gone: navigation is now real links and full page loads.
    Keep only the behaviour each individual page still needs."""
    js = re.sub(r'function showPage\(id\)\{.*?\n\}\n', '', js, flags=re.S)
    js = re.sub(r"// Ensure homepage is shown on load.*?\n\}\);", '', js, flags=re.S)
    js = js.replace("""function toggleMenu(){
  const open=document.getElementById('mobile-menu').classList.toggle('open');
  const burger=document.querySelector('.hamburger');
  if(burger)burger.setAttribute('aria-expanded',open?'true':'false');
}""", """function toggleMenu(){
  const open=document.getElementById('mobile-menu').classList.toggle('open');
  const burger=document.querySelector('.hamburger');
  if(burger)burger.setAttribute('aria-expanded',open?'true':'false');
}""")
    js += """

// Tabs and filters still set aria state on load.
document.addEventListener('DOMContentLoaded',function(){
  document.querySelectorAll('.media-tab,.s-tab,.filter-btn').forEach(function(b){
    b.setAttribute('aria-pressed',b.classList.contains('active')?'true':'false');
  });
});
"""
    return js


def nav_for(nav, nav_id):
    """Point the shared nav at real URLs and mark the current page."""
    out = nav
    for slug in ORDER:
        href = '/' + PAGES[slug][0]
        # main nav: <a onclick="showPage('x')" id="nav-x" ...>
        out = re.sub(
            rf'<a onclick="showPage\(\'{slug}\'\)" id="nav-{slug}"([^>]*)>',
            lambda m, h=href: f'<a href="{h}" id="nav-{slug}"{strip_ctrl(m.group(1))}>',
            out)
        # mobile menu: <a onclick="showPage('x');toggleMenu()" ...>
        out = re.sub(
            rf'<a onclick="showPage\(\'{slug}\'\);toggleMenu\(\)"([^>]*)>',
            lambda m, h=href: f'<a href="{h}"{strip_ctrl(m.group(1))}>',
            out)
    # logo and the membership call-to-action
    out = out.replace('<div class="nav-logo" onclick="showPage(\'home\')" role="button" tabindex="0">',
                      '<a class="nav-logo" href="/">')
    out = re.sub(r'</div>\s*(?=\s*<ul class="nav-links">)', '</a>\n    ', out, count=1)
    out = re.sub(r'<a class="nav-cta" onclick="showPage\(\'membership\'\)"[^>]*>',
                 '<a class="nav-cta" href="/membership/">', out)

    # Only the current page carries .active, and it alone gets aria-current.
    for slug in ORDER:
        out = out.replace(f'id="nav-{slug}" class="active"', f'id="nav-{slug}"')
    if nav_id == 'membership':
        # Membership is the call-to-action button, not a nav-links item.
        out = out.replace('<a class="nav-cta" href="/membership/">',
                          '<a class="nav-cta active" href="/membership/" aria-current="page">')
    else:
        out = out.replace(f'id="nav-{nav_id}"', f'id="nav-{nav_id}" class="active" aria-current="page"', 1)
    return out


def strip_ctrl(attrs):
    """Real links do not need the button role or an explicit tabindex."""
    attrs = attrs.replace(' role="button"', '').replace(' tabindex="0"', '')
    return attrs


def body_links(html):
    """In-page calls to showPage() become real links.

    The element's closing tag has to move too. Rewriting only the opening tag
    leaves <a ...></div>, which is what broke the first build: mismatched tags
    produced hundreds of nameless links and destroyed the footer lists. So walk
    forward from each match, counting nesting depth, and rewrite both ends.
    """
    open_re = re.compile(r'<(div|span|a|li)((?:[^>"]|"[^"]*")*?)onclick="showPage\(\'(\w+)\'\)"((?:[^>"]|"[^"]*")*?)>')
    while True:
        m = open_re.search(html)
        if not m:
            return html
        tag, pre, slug, post = m.group(1), m.group(2), m.group(3), m.group(4)
        href = '/' + PAGES[slug][0] if slug in PAGES else '/'

        # Find this element's own closing tag, skipping nested same-name tags.
        depth, i = 1, m.end()
        tag_re = re.compile(rf'<(/?){tag}\b[^>]*>')
        close_start = close_end = None
        while depth:
            t = tag_re.search(html, i)
            if not t:
                raise SystemExit(f'build: unbalanced <{tag}> around showPage({slug})')
            depth += -1 if t.group(1) else 1
            i = t.end()
            if depth == 0:
                close_start, close_end = t.start(), t.end()

        attrs = (strip_ctrl(pre) + strip_ctrl(post)).rstrip()
        html = (html[:m.start()]
                + f'<a{attrs} href="{href}">'
                + html[m.end():close_start]
                + '</a>'
                + html[close_end:])


def jsonld(slug, path, title, desc):
    if slug == 'home':
        return ''   # the organisation graph already lives in the shared head
    return f'''
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "WebPage",
  "@id": "{ORIGIN}/{path}#webpage",
  "url": "{ORIGIN}/{path}",
  "name": {title!r},
  "description": {desc!r},
  "isPartOf": {{ "@id": "{ORIGIN}/#website" }},
  "about": {{ "@id": "{ORIGIN}/#organization" }},
  "breadcrumb": {{
    "@type": "BreadcrumbList",
    "itemListElement": [
      {{ "@type": "ListItem", "position": 1, "name": "Home", "item": "{ORIGIN}/" }},
      {{ "@type": "ListItem", "position": 2, "name": {title.split(' | ')[0]!r}, "item": "{ORIGIN}/{path}" }}
    ]
  }}
}}
</script>'''.replace("'", '"')


ORG_GRAPH = None


def render(slug, path, nav_id, title, desc, nav, footer, sprite, body):
    global ORG_GRAPH
    if ORG_GRAPH is None:
        ORG_GRAPH = grab(r'(<script type="application/ld\+json">.*?</script>)',
                         open(SRC, encoding='utf-8').read()).group(1)
    url = f'{ORIGIN}/{path}'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<!-- Generated by build.py from src/site.html — edit that file, then rebuild. -->
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#007749">

<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230A0A0A'/%3E%3Cpath d='M4 4h24L4 28z' fill='%23007749'/%3E%3Cpath d='M28 4v24H4z' fill='%23FED100'/%3E%3Ctext x='16' y='21' font-family='Impact,sans-serif' font-size='13' text-anchor='middle' fill='%230A0A0A'%3EJ%3C/text%3E%3C/svg%3E">
<link rel="apple-touch-icon" href="/logo.jpg">

<meta property="og:type" content="website">
<meta property="og:site_name" content="World Taekwondo Jamaica">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ORIGIN}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="World Taekwondo Jamaica — Jamaica's Member National Association under World Taekwondo">
<meta property="og:locale" content="en_JM">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{ORIGIN}/og-image.jpg">
<meta name="twitter:image:alt" content="World Taekwondo Jamaica — Jamaica's Member National Association under World Taekwondo">

{ORG_GRAPH if slug == 'home' else ''}{jsonld(slug, path, title, desc)}

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Oswald:wght@400;500;600;700&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Oswald:wght@400;500;600;700&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Oswald:wght@400;500;600;700&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap"></noscript>
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<a class="skip-link" href="#main-content">Skip to main content</a>
{sprite}
{body_links(nav_for(nav, nav_id))}

<main id="main-content" tabindex="-1">
<div class="page active">
{body_links(body)}
</div>
</main>

{body_links(footer)}

<script src="/app.js"></script>
</body>
</html>
'''


def sitemap():
    rows = '\n'.join(
        f'  <url>\n    <loc>{ORIGIN}/{PAGES[s][0]}</loc>\n'
        f'    <lastmod>2026-08-07</lastmod>\n'
        f'    <changefreq>{"weekly" if s in ("home","news","events") else "monthly"}</changefreq>\n'
        f'    <priority>{"1.0" if s == "home" else "0.8"}</priority>\n  </url>'
        for s in ORDER)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f'{rows}\n</urlset>\n')


if __name__ == '__main__':
    main()
