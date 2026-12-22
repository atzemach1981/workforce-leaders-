#!/usr/bin/env python3
"""Generate the static pages of the site from assets/leaders.js.

  index.html                    home
  category/<key>.html           one page per category (4)
  leader/<id>.html              one page per honoree

Run after scripts/build_from_final.py (which rebuilds assets/leaders.js):
  python3 scripts/build_site.py [--site-url https://example.com/workforce-leaders]

--site-url (no trailing slash) makes canonical and og:image URLs absolute, which
LinkedIn / social previews need. Without it the tags use relative paths.
Styling lives in assets/site.css, behaviour in assets/site.js: edit those, not the output.
"""
import argparse, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = [
    ('global', 'Global Workforce Leaders'),
    ('contingent', 'Contingent Workforce Leaders'),
    ('rising', 'Workforce Disruptors & Rising Stars'),
    ('ai', 'AI Workforce Leaders'),
]
CAT_LABEL = dict(CATS)
REGIONS = {'global': 'Global', 'israel': 'Israel', 'apac': 'APAC', 'neurope': 'Northern Europe', 'gcc': 'GCC', 'latam': 'Latin America'}
SITE = 'Global Workforce Leaders 2026, Selected by Papaya Global'
e = html.escape

# The "Nominate for 2027" form and every CTA that leads to it. Set to True to bring them back, then rebuild.
NOMINATE_ENABLED = False
NOM_ON = re.compile(r'<!--nom-->(.*?)<!--/nom-->', re.S)
NOM_OFF = re.compile(r'<!--nom-off:(.*?):nom-off-->', re.S)


def nom_cta(markup):
    """CTA markup that is only shown while NOMINATE_ENABLED."""
    return markup if NOMINATE_ENABLED else ''


def toggle_static(path):
    """methodology.html / press.html are hand-maintained: their nominate CTAs sit between <!--nom--> markers."""
    t = open(path, encoding='utf-8').read()
    t = re.sub(r'<!--nomform-off-->|<!--nomform-->.*?<!--/nomform-->', lambda m: ('<!--nomform-->' + nominate() + '<!--/nomform-->') if NOMINATE_ENABLED else '<!--nomform-off-->', t, flags=re.S)
    t = NOM_OFF.sub(lambda m: '<!--nom-->' + m.group(1) + '<!--/nom-->', t)
    if not NOMINATE_ENABLED:
        t = NOM_ON.sub(lambda m: '<!--nom-off:' + m.group(1) + ':nom-off-->', t)
    open(path, 'w', encoding='utf-8').write(t)


def load():
    s = open(os.path.join(ROOT, 'assets/leaders.js'), encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def clean_dir(d):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)


def ver(name):
    import hashlib
    return hashlib.md5(open(os.path.join(ROOT, 'assets', name), 'rb').read()).hexdigest()[:8]


def head(title, desc, base, page, site_url, path, image=None):
    clean = '' if path == 'index.html' else path[:-5] if path.endswith('.html') else path
    canon = (site_url + '/' + clean) if site_url else None
    img = image and ((site_url + '/' + image) if site_url else base + image)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{e(title)}</title>
<meta name="description" content="{e(desc, True)}" />
<meta property="og:type" content="{'profile' if page['type'] == 'profile' else 'website'}" />
<meta property="og:site_name" content="{e(SITE)}" />
<meta property="og:title" content="{e(title, True)}" />
<meta property="og:description" content="{e(desc, True)}" />
{f'<meta property="og:image" content="{e(img, True)}" />' if img else ''}
{f'<link rel="canonical" href="{e(canon, True)}" />' if canon else ''}
<meta name="twitter:card" content="summary_large_image" />
<link rel="icon" href="{base}assets/favicon.svg?v={ver('favicon.svg')}" type="image/svg+xml" />
<link rel="icon" href="{base}assets/favicon-32.png?v={ver('favicon-32.png')}" sizes="32x32" type="image/png" />
<link rel="apple-touch-icon" href="{base}assets/apple-touch-icon.png?v={ver('apple-touch-icon.png')}" />
<link rel="stylesheet" href="{base}assets/site.css?v={ver("site.css")}" />
</head>
<body>
<div id="papaya-lp" class="{'view-cat' if page['type'] != 'home' else ''}{' view-profile' if page['type'] == 'profile' else ''}">
'''


def header(base):
    home = '/'
    mcats = ''.join(f'<a href="/category/{k}">{e(l)}</a>' for k, l in CATS)
    return f'''
  <header class="topnav">
    <div class="topnav-in">
      <a class="brand" href="{home}" aria-label="Global Workforce Leaders by Papaya Global — home"><span class="brand-in"><img class="bt" src="{base}assets/hero-line-top.svg?v={ver('hero-line-top.svg')}" alt=""><span class="bp">Global<br>Workforce<br>Leaders</span><img class="bb" src="{base}assets/hero-title-underline.svg?v={ver('hero-title-underline.svg')}" alt=""></span></a>
      <nav class="navlinks" id="navLinks" aria-label="Categories"></nav>
      <a class="nav-link-ed" href="/methodology">Methodology</a>
      {nom_cta('<a class="nav-nom" href="/#nominate">Nominate for 2027</a>')}
      <div class="nav-search"><div class="search-wrap" id="searchWrap">
        <button class="search-btn" id="searchBtn" type="button" aria-label="Search leaders" aria-expanded="false" aria-controls="q">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
        </button>
        <input class="search" id="q" type="search" placeholder="Search by name or company" aria-label="Search leaders by name or company" autocomplete="off" tabindex="-1" />
        </div><div class="search-res" id="searchRes" role="listbox"></div></div>
      <button class="burger" id="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mnav"><span></span><span></span><span></span></button>
    </div>

    <div class="scroll-progress" id="scrollProgress" aria-hidden="true"></div>
  </header>
  <div class="mnav-bd" id="mnavBd"></div>
  <aside class="mnav" id="mnav" aria-label="Menu" aria-hidden="true">
    <div class="mnav-top"><span>Menu</span><button class="mnav-x" id="mnavX" type="button" aria-label="Close menu"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg></button></div>
    <div class="mnav-search"><input id="mq" type="search" placeholder="Search by name or company" aria-label="Search leaders by name or company" autocomplete="off"><div class="mnav-res" id="mres"></div></div>
    <span class="mnav-h">Categories</span>
    {mcats}
    <span class="mnav-h">More</span>
    <a href="/methodology">Methodology</a>
    <a href="/press">Press</a>
    {nom_cta('<a class="mnav-nom" href="/#nominate">Nominate for 2027</a>')}
  </aside>
'''


def nominate():
    return f'''
  <section class="nominate" id="nominate" aria-labelledby="nomTitle">
    <div class="nom-in">
      <div class="nom-copy">
        <h2 id="nomTitle">Nominate for <em>2027</em></h2>
        <p>Know someone shaping how global teams hire, pay and grow? Leave your details and we will be in touch about the 2027 list. Nominations are reviewed against the same published criteria.</p>
      </div>
      <form class="nom-form" id="nomForm" novalidate>
        <div><label for="nf1">First name</label><input id="nf1" name="firstname" type="text" required autocomplete="given-name"></div>
        <div><label for="nf2">Last name</label><input id="nf2" name="lastname" type="text" required autocomplete="family-name"></div>
        <div class="full"><label for="nf3">Work email</label><input id="nf3" name="email" type="email" required autocomplete="email"></div>
        <div class="full"><label for="nf4">Your email</label><input id="nf4" name="your_email" type="email" required autocomplete="email"></div>
        <div class="hp" aria-hidden="true"><label>Website<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
        <label class="full chk"><input type="checkbox" name="consent" required><span>I agree that Papaya Global may store the details above to review this nomination and contact me about it.</span></label>
        <div class="full nom-submit"><button class="btn-primary" id="nomSubmit" type="submit">Submit nomination</button><span class="nom-msg" id="nomMsg" role="status" aria-live="polite"></span></div>
        <div class="nom-done" role="status"><strong>Thank you.</strong><p>Your nomination is in. We will review it for the 2027 list.</p></div>
      </form>
    </div>
  </section>
'''


def footer(base):
    return f'''
  <footer class="legal">
    <div class="legal-in">
      <div class="legal-brand"><p class="by">Global Workforce Leaders 2026</p><p class="sel">Selected by <b>Papaya Global</b></p></div>
      <nav class="legal-links" aria-label="Editorial pages"><span>Read</span><a href="/methodology">Methodology</a><a href="/press">Press</a>{nom_cta('<a href="/#nominate">Nominate for 2027</a>')}</nav>
    </div>
    <p class="legal-note">An editorial selection by Papaya Global. Inclusion reflects a review of public sources. It is not an endorsement by, partnership with, or employment relationship with Papaya Global, and no place on the list can be bought.</p>
  </footer>
</div>

<script src="{base}assets/leaders.js?v={ver("leaders.js")}"></script>
{nom_cta('<script src="' + base + 'assets/nominate-config.js?v=' + ver("nominate-config.js") + '"></script>')}
'''


def tail(base, page):
    return f'''<script>window.PAGE = {json.dumps(page)};</script>
<script src="{base}assets/site.js?v={ver("site.js")}"></script>
</body>
</html>
'''


def page(path, title, desc, body, page_cfg, site_url, image=None):
    base = '../' * path.count('/')
    page_cfg = dict(page_cfg, base=base)
    out = head(title, desc, base, page_cfg, site_url, path, image) + header(base) + body(base) + (nominate() if NOMINATE_ENABLED else '') + footer(base) + tail(base, page_cfg)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(out)


def home_body(base):
    return ('''
  <section class="hero">
    <canvas class="hero-bg" id="heroBg" aria-hidden="true"></canvas>
    <div class="hero-inner">
      <div class="hero-stack">
        <p class="hero-edition"><span>The 2026 Edition</span></p>
        <div class="bm-box">
          <div class="hero-badge bm-badge">
            <img class="line-top" src="assets/hero-line-top.svg?v=@@LT@@" alt="" />
            <p><span class="ln"><span style="--i:0">Global</span></span><span class="ln"><span style="--i:1">Workforce</span></span><span class="ln"><span style="--i:2">Leaders</span></span></p>
            <img class="line-bottom" src="assets/hero-title-underline.svg?v=@@UL@@" alt="" />
          </div>
        </div>
        <p class="hero-selected"><span>Selected by</span> <b>Papaya Global</b></p>
      </div>
    </div>
  </section>

  <section class="people logo-strip" aria-label="Companies represented on the 2026 list">
    <div class="people-track logo-track" id="peopleTrack"><span class="logo-item logo-openai"><img src="assets/logos/strip/openai.svg" alt="OpenAI" loading="lazy" decoding="async"></span><span class="logo-item logo-databricks"><img src="assets/logos/strip/databricks.svg" alt="Databricks" loading="lazy" decoding="async"></span><span class="logo-item logo-spotify"><img src="assets/logos/strip/spotify.svg" alt="Spotify" loading="lazy" decoding="async"></span><span class="logo-item logo-apple"><img src="assets/logos/strip/apple.svg" alt="Apple" loading="lazy" decoding="async"></span><span class="logo-item logo-amazon"><img src="assets/logos/strip/amazon.svg" alt="Amazon" loading="lazy" decoding="async"></span><span class="logo-item logo-asml"><img src="assets/logos/strip/asml.svg" alt="ASML" loading="lazy" decoding="async"></span><span class="logo-item logo-snowflake"><img src="assets/logos/strip/snowflake.svg" alt="Snowflake" loading="lazy" decoding="async"></span><span class="logo-item logo-waymo"><img src="assets/logos/strip/waymo.svg" alt="Waymo" loading="lazy" decoding="async"></span><span class="logo-item logo-paloalto"><img src="assets/logos/strip/paloalto.svg" alt="Palo Alto Networks" loading="lazy" decoding="async"></span><span class="logo-item logo-micron"><img src="assets/logos/strip/micron.svg" alt="Micron" loading="lazy" decoding="async"></span><span class="logo-item logo-adyen"><img src="assets/logos/strip/adyen.svg" alt="Adyen" loading="lazy" decoding="async"></span><span class="logo-item logo-atlassian"><img src="assets/logos/strip/atlassian.svg" alt="Atlassian" loading="lazy" decoding="async"></span><span class="logo-item logo-runway"><img src="assets/logos/strip/runway.png" alt="Runway" loading="lazy" decoding="async"></span><span class="logo-item logo-verizon"><img src="assets/logos/strip/verizon.svg" alt="Verizon" loading="lazy" decoding="async"></span><span class="logo-item logo-nokia"><img src="assets/logos/strip/nokia.svg" alt="Nokia" loading="lazy" decoding="async"></span><span class="logo-item logo-robinhood"><img src="assets/logos/strip/robinhood.svg" alt="Robinhood" loading="lazy" decoding="async"></span><span class="logo-item logo-intuit"><img src="assets/logos/strip/intuit.svg" alt="Intuit" loading="lazy" decoding="async"></span><span class="logo-item logo-twilio"><img src="assets/logos/strip/twilio.svg" alt="Twilio" loading="lazy" decoding="async"></span><span class="logo-item logo-cloudera"><img src="assets/logos/strip/cloudera.svg" alt="Cloudera" loading="lazy" decoding="async"></span><span class="logo-item logo-schneider"><img src="assets/logos/strip/schneider.svg" alt="Schneider Electric" loading="lazy" decoding="async"></span><span class="logo-item logo-google"><img src="assets/logos/strip/google.svg" alt="Google" loading="lazy" decoding="async"></span><span class="logo-item logo-microsoft"><img src="assets/logos/strip/microsoft.svg" alt="Microsoft" loading="lazy" decoding="async"></span><span class="logo-item logo-meta"><img src="assets/logos/strip/meta.svg" alt="Meta" loading="lazy" decoding="async"></span><span class="logo-item logo-nvidia"><img src="assets/logos/strip/nvidia.svg" alt="NVIDIA" loading="lazy" decoding="async"></span><span class="logo-item logo-stripe"><img src="assets/logos/strip/stripe.svg" alt="Stripe" loading="lazy" decoding="async"></span><span class="logo-item logo-anthropic"><img src="assets/logos/strip/anthropic.svg" alt="Anthropic" loading="lazy" decoding="async"></span><span class="logo-item logo-netflix"><img src="assets/logos/strip/netflix.svg" alt="Netflix" loading="lazy" decoding="async"></span><span class="logo-item logo-cisco"><img src="assets/logos/strip/cisco.svg" alt="Cisco" loading="lazy" decoding="async"></span><span class="logo-item logo-sap"><img src="assets/logos/strip/sap.svg" alt="SAP" loading="lazy" decoding="async"></span><span class="logo-item logo-ibm"><img src="assets/logos/strip/ibm.svg" alt="IBM" loading="lazy" decoding="async"></span><span class="logo-item logo-siemens"><img src="assets/logos/strip/siemens.svg" alt="Siemens" loading="lazy" decoding="async"></span><span class="logo-item logo-servicenow"><img src="assets/logos/strip/servicenow.svg" alt="ServiceNow" loading="lazy" decoding="async"></span></div>
  </section>

  <section class="lead">
    <div class="lead-inner">
      <h1><span>The people shaping</span> <span>how global teams</span> <span>hire, pay, and grow</span></h1>
      <div class="lead-side">
        <p class="hero-sub">AI is reshaping HR, contingent talent is becoming core to workforce strategy, and hiring globally means something different than it did two years ago. The 2026 Global Workforce Leaders are 200 executives and operators driving that change, across four categories. Each one was selected on the strength of public evidence, and every profile shows its sources.</p>
        <a class="hero-btn" href="#cats">View full 2026 list</a>
      </div>
    </div>
    <div class="lead-film" id="filmPlayer">
      <video src="assets/film/film-2026.mp4" poster="assets/film/film-2026-poster.jpg" playsinline preload="metadata"></video>
      <div class="film-cover" aria-hidden="true"><span class="film-tag">The 2026 film</span></div>
      <button class="film-play" type="button" aria-label="Play the 2026 film"><svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></button>
    </div>
  </section>

  <section class="cats" id="cats" aria-label="Categories"><div class="cats-bg" aria-hidden="true"><canvas class="hero-bg" id="rowsBg"></canvas></div><h2 class="cats-title">Meet the Papaya Global Workforce Leaders</h2><div class="cats-list" id="catsList"></div></section>

  <section class="nm-stats" aria-labelledby="nmStatsT">
    <canvas class="hero-bg" id="numBg" data-tone="light" aria-hidden="true"></canvas>
    <div class="nm-wrap">
      <span class="nm-kicker">By the numbers</span>
      <h2 id="nmStatsT" class="nm-h">The 2026 list at a glance</h2>
      <div class="nm-cards">
        <div class="nm-card"><b>200</b><h3>Honorees</h3><p>Fifty leaders in each of four categories.</p></div>
        <div class="nm-card"><b>200</b><h3>Companies</h3><p>One honoree per company across the 2026 list.</p></div>
        <div class="nm-card"><b>944</b><h3>Sources</h3><p>Public sources behind the 200, listed in one place.</p></div>
        <div class="nm-card"><b>4</b><h3>Categories</h3><p>Global, contingent, rising and AI workforce leaders.</p><a class="nm-link" href="/methodology">Read the methodology <span aria-hidden="true">&rarr;</span></a></div>
      </div>
    </div>
  </section>

  <section class="nm-method" id="nmMethod" aria-labelledby="nmMethodT">
    <div class="nm-wrap">
      <div class="nm-method-head">
        <span class="nm-kicker">Methodology</span>
        <h2 id="nmMethodT" class="nm-h">How the 200 were selected</h2>
        <p>Every honoree was reviewed against the same standard: a current role, a public record, and evidence that belongs to the person rather than only to their company. The 200 are listed alphabetically within each category. There is no ranking.</p>
        <a class="nm-link" href="/methodology">Read full methodology <span aria-hidden="true">&rarr;</span></a>
      </div>
      <ol class="nm-steps">
        <li><span class="nm-n">1</span><div><h3>A current seat</h3><p>A present role leading people, workforce, contingent talent or global payroll at their organization.</p></div></li>
        <li><span class="nm-n">2</span><div><h3>Public evidence</h3><p>At least two verified public sources per honoree, such as company pages, interviews, talks, bylined writing and their own posts.</p></div></li>
        <li><span class="nm-n">3</span><div><h3>Personal signal</h3><p>Weight goes to what the leader has said, written or done in public, not to company announcements alone.</p></div></li>
      </ol>
    </div>
  </section>
''').replace('@@LT@@', ver('hero-line-top.svg')).replace('@@UL@@', ver('hero-title-underline.svg'))


def cat_body(base):
    return f'''
  <section class="directory" id="directory">
    <div class="cat-bg" aria-hidden="true"><canvas class="hero-bg" id="catBg"></canvas></div>
    <div class="directory-inner">
    <nav class="cat-nav" aria-label="Category navigation"><a class="back" href="/#cats">&larr;&nbsp; All categories</a><a class="back next-cat" href="#">Next category &nbsp;&rarr;</a></nav>
    <h1 class="cat-title" id="dirTitle"></h1>
    <div class="cat-meta">
      <div class="cat-l">
        <div class="cat-count"><b id="dirCount"></b></div>
        <p class="cat-tag" id="catTag"></p>
      </div>
      <p class="cat-desc" id="catDesc"></p>
    </div>
    <hr class="cat-hr">
    <div class="filters"><div class="regions" id="regions"></div></div>
    <div class="cards" id="cards"></div>
    <nav class="cat-nav cat-nav-end" aria-label="Category navigation"><a class="back" href="/#cats">&larr;&nbsp; All categories</a><a class="back next-cat" href="#">Next category &nbsp;&rarr;</a></nav>
    <div class="note">
    <div class="note-inner">
      <p><strong>How this list was built &mdash;</strong> each name reflects publicly available information connected to workforce strategy, contingent talent, AI in HR, or global people operations. Inclusion reflects visibility, not an endorsement of or partnership with Papaya Global.</p>
      <span>Updated October 2026</span>
    </div>
  </div>
    </div>
  </section>
'''


def evidence(p):
    arts = p.get('articles') or []
    if not arts:
        return ''
    rows = ''
    for i, u in enumerate(arts, 1):
        host = re.sub(r'^www\.', '', re.sub(r'^https?://', '', u).split('/')[0])
        rows += (f'<li><span class="ev-n">{i:02d}</span><span class="ev-h">{e(host)}</span>'
                 f'<a class="ev-u" href="{e(u, True)}" target="_blank" rel="noopener noreferrer">{e(u)}</a></li>')
    return f'<section class="pf-ev" aria-labelledby="evT"><h2 id="evT">Evidence trail</h2><ol>{rows}</ol></section>'


LI_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">'
           '<path d="M20.45 20.45h-3.56v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>')


def cap(p):
    role = ', '.join(x for x in (p.get('title'), p.get('company')) if x)
    return f'{p["name"]}' + (f', {role},' if role else '') + ' is on the 2026 Global Workforce Leaders list by Papaya Global.'


def sector_mates(p):
    return [q for q in ALL_PEOPLE if q.get('sector') == p.get('sector') and q['id'] != p['id']] if p.get('sector') else []


def mates_html(base, lst):
    if not lst:
        return ''
    cards = ''
    for q in lst:
        img = (f'<img src="{base}{q["photo"]}" alt="" loading="lazy">' if q.get('photo')
               else '<span class="initials">' + e(''.join(w[0] for w in q['name'].split())[:2]) + '</span>')
        sub = ', '.join(x for x in (q.get('title'), q.get('company')) if x)
        cards += (f'<a class="mm" href="/leader/{q["id"]}"><span class="mm-p">{img}</span>'
                  f'<strong>{e(q["name"])}</strong><span>{e(sub)}</span></a>')
    return f'<section class="pf-more" aria-labelledby="mrT"><h2 id="mrT">More in this sector</h2><div class="mm-grid">{cards}</div></section>'


ALL_PEOPLE = []


def profile_body(p, memberships, mates=()):
    def body(base):
        photo = (f'<img src="{base}{p["photo"]}" alt="{e(p["name"], True)}">' if p.get('photo')
                 else '<span class="initials">' + e(''.join(w[0] for w in p['name'].split())[:2]) + '</span>')
        first = memberships[0]
        crumbs = ' / '.join(f'<a href="{base}{u}">{e(l)}</a>' for l, u in memberships[:1])
        chips = ''.join(f'<a href="{base}{u}">{e(l)}</a>' for l, u in memberships)

        def sec(t):
            if not t:
                return ''
            return '<div class="pf-bio">' + ''.join(f'<p>{e(x)}</p>' for x in t.split('\n') if x.strip()) + '</div>'

        def field(label, inner, raw=False):
            return f'<div class="pf-f"><span>{label}</span><div>{inner}</div></div>'
        li = (f'<a class="btn-ghost" href="{e(p["linkedin"], True)}" target="_blank" rel="noopener noreferrer">LinkedIn profile</a>' if p.get('linkedin') else '')
        role = ', '.join(x for x in (p.get('title'), p.get('company')) if x)
        return f'''
  <section class="directory" id="directory">
    <div class="cat-bg" aria-hidden="true"><canvas class="hero-bg" id="catBg"></canvas></div>
    <div class="directory-inner">
    <nav class="cat-nav" aria-label="Back"><a class="back" href="{first[1]}">&larr;&nbsp; {e(p.get('sector') or first[0])} honorees</a></nav>
    <article class="pf">
      <div class="pf-body">
        <h1 class="pf-name">{e(p["name"])}</h1>
        <p class="pf-role">{e(p.get("title") or "")}</p>
        <p class="pf-co">{e(p.get("company") or "")}</p>
        {field("Sector", e(p["sector"])) if p.get("sector") else ""}
        <div class="pf-f"><span>Profile</span><div class="pf-row">{f'<a class="pf-li" href="{e(p["linkedin"], True)}" target="_blank" rel="noopener noreferrer">{LI_ICON}<span>LinkedIn</span></a>' if p.get("linkedin") else ""}<button class="pf-share" id="copyLink" type="button" data-title="{e(p["name"], True)}" data-caption="{e(cap(p), True)}">Share</button></div></div>
        {sec(p.get('about'))}
      </div>
      <div class="pf-photo">{photo}</div>
    </article>
    {evidence(p)}
    {mates_html(base, mates)}
    </div>
  </section>
'''
    return body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site-url', default='')
    a = ap.parse_args()
    site_url = a.site_url.rstrip('/')
    D = load()

    clean_dir(os.path.join(ROOT, 'category'))
    clean_dir(os.path.join(ROOT, 'leader'))

    page('index.html', SITE, 'The 200 people shaping how global teams hire, pay, and grow: the 2026 Global Workforce Leaders, selected by Papaya Global.',
         home_body, {'type': 'home'}, site_url)

    for key, label in CATS:
        page(f'category/{key}.html', f'{label} | {SITE}', f'{label}: honorees on the 2026 Global Workforce Leaders list by Papaya Global.',
             cat_body, {'type': 'cat', 'cat': key}, site_url)

    # who is on which list
    people, member = {}, {}

    for cat, label in CATS:
        for p in D.get(cat, []):
            people.setdefault(p['id'], p)
            member.setdefault(p['id'], []).append((label, f'/category/{cat}'))

    ALL_PEOPLE.extend(people.values())
    for pid, p in people.items():
        role = ', '.join(x for x in (p.get('title'), p.get('company')) if x)
        about = re.sub(r'\s+', ' ', (p.get('about') or p.get('focus') or '')).strip()
        desc = f'{p["name"]}, {role}. ' + (about[:140].rstrip() + ('…' if len(about) > 140 else '') if about else '2026 Global Workforce Leaders honoree.')
        page(f'leader/{pid}.html', ' · '.join(x for x in (p['name'], p.get('company')) if x), desc, profile_body(p, member[pid], sector_mates(p)),
             {'type': 'profile', 'id': pid}, site_url, p.get('photo'))
    for f in ('methodology.html', 'press.html'):
        toggle_static(os.path.join(ROOT, f))
    print(f'wrote index.html, {len(CATS)} category pages, {len(people)} leader pages')


if __name__ == '__main__':
    main()
