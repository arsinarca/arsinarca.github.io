"""Χτίζει το στατικό site του arsinarca.com στον φάκελο docs/.

    python3 tools/build.py

Δεδομένα:
  data/pages.yaml               αρχική, σχετικά, ιδρύτρια
  data/members/<slug>.yaml      ένα αρχείο ανά μέλος (ενεργό ή προηγούμενο)
  data/exhibitions/<slug>.yaml  ένα αρχείο ανά έκθεση/δράση
Εικόνες: _export/uploads/<έτος>/<μήνας>/... -> docs/wp-content/uploads/...
Βγάζει επίσης το ΕΛΛΕΙΨΕΙΣ.md: τι λείπει ανά μέλος και έκθεση.
"""
import os, re, glob, shutil, html, urllib.parse, datetime
import yaml
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs')
SRC_UP = os.path.join(ROOT, '_export', 'uploads')
DATA = os.path.join(ROOT, 'data')
DOMAIN = 'arsinarca.com'
MAXW = 1920
TODAY = datetime.date.today().isoformat()
E = html.escape
LANGS = ('el', 'en')


def load(p):
    return yaml.safe_load(open(p, encoding='utf8'))


PAGES = load(os.path.join(DATA, 'pages.yaml'))
MEMBERS = sorted((load(f) for f in glob.glob(os.path.join(DATA, 'members', '[!_]*.yaml'))), key=lambda m: (m.get('order', 999), m['slug']))
ALL_EX = [load(f) for f in glob.glob(os.path.join(DATA, 'exhibitions', '[!_]*.yaml'))]
EXS = sorted((e for e in ALL_EX if not e.get('draft')), key=lambda e: (str(e.get('date') or e['year']), e['slug']), reverse=True)
EXBY = {e['slug']: e for e in EXS}
MBY = {m['slug']: m for m in MEMBERS}

# ---------------------------------------------------------------- διαδρομές
PATHS = {
    'el': {'home': '', 'about': 'σχετικά-με-εμάς/', 'founder': 'διονυσοπούλου-ελισσάβετ/', 'members': 'μέλη/', 'events': 'δράσεις/'},
    'en': {'home': 'en/home-en/', 'about': 'en/about/', 'founder': 'en/elizabeth-dionyssopoulou/', 'members': 'en/team-members/', 'events': 'en/events/'},
}
HERO = {
    'home': '2025/02/thumbnail.jpg',
    'about': '2026/09/0-02-05-a63ded5087b37a98f4060bf924a2d449fda6835d958eb7c5a30d52c9fbf0231d_71fb5d8e0801bb53-e1788790278770.jpg',
    'founder': '2026/09/0-02-05-a5d7691a701928d1d41c8921de50e784006bff4366b940076292617746d89e83_6ac4ea9d2715c2ad.jpg',
    'members': '2026/09/0-02-05-72df2d65d6abcee42c270b7e5b02f84d4347186a631c5b358d5824a3df5c3eab_40cecbd394707ee4.jpg',
    'events': '2026/09/cheap-art.jpg',
    'contact': '2021/11/footer-hero-big.jpg',
}
LOGO = '2025/02/cropped-logo-e1740239877154.jpg'
GROUPS = {'artinabox': {'el': 'Art in a Box / Ars in Arca', 'en': 'Art in a Box / Ars in Arca'},
          'xaraktiki': {'el': 'Ομάδα Χαρακτικής', 'en': 'Printmaking Group'}}
# ιστορικό ονομάτων της ομάδας (data/group.yaml)
NAMES = load(os.path.join(DATA, 'group.yaml'))['names']


def group_name(year):
    """Το όνομα της ομάδας τη συγκεκριμένη χρονιά (Art in a Box ως το 2026, Ars in Arca από το 2027)."""
    for n in NAMES:
        if n['from'] <= int(year) <= (n.get('until') or 9999):
            return n['name']
    return NAMES[-1]['name']
T = {
    'el': {'menu': ['Αρχική', 'Σχετικά με Εμάς', 'Η Ψυχή της Ομάδας', 'Μέλη Ομάδας', 'Δράσεις'], 'more': 'Περισσότερα',
           'skip': 'Μετάβαση στο περιεχόμενο', 'site': 'ArsInArca', 'footer': 'Art in a Box gr',
           'prev': 'Προηγούμενο', 'next': 'Επόμενο', 'menuBtn': 'Μενού',
           'desc': 'Ψυχογεωγραφία και Εικαστικές Αναπαραστάσεις του δημόσιου χώρου',
           'events': 'Δράσεις & Εκθέσεις', 'all': 'Όλες', 'upcoming': 'Προσεχώς', 'allEvents': 'Όλες οι δράσεις',
           'participants': 'Συμμετέχουν', 'works': 'Έργα', 'curator': 'Επιμέλεια', 'former': 'Προηγούμενα μέλη',
           'participations': 'Συμμετοχές σε δράσεις της ομάδας',
           'worksTitle': 'Έργα, Εκθέσεις & Συμμετοχές', 'website': 'Προσωπική ιστοσελίδα'},
    'en': {'menu': ['Home', 'About', 'The Heart of the Team', 'Team Members', 'Events'], 'more': 'Read More',
           'skip': 'Skip to content', 'site': 'ArsInArca', 'footer': 'Art in a Box gr',
           'prev': 'Previous', 'next': 'Next', 'menuBtn': 'Menu',
           'desc': 'Psychogeography and Visual Representations of Public Space',
           'events': 'Events & Exhibitions', 'all': 'All', 'upcoming': 'Upcoming', 'allEvents': 'All events',
           'participants': 'Participants', 'works': 'Works', 'curator': 'Curated by', 'former': 'Former members',
           'participations': 'Participation in group events',
           'worksTitle': 'Projects, Exhibitions & Participations', 'website': 'Personal website'},
}
SOCIAL = {'facebook': 'https://www.facebook.com/groups/4151988291507275/', 'instagram': 'https://www.instagram.com/artinabox.gr/'}


def member_path(m, lang):
    if m.get('status') == 'founder':
        return PATHS[lang]['founder']
    if m.get('page') and m['page'].get(lang):
        return m['page'][lang]
    return PATHS[lang]['members'] + m['slug'] + '/'


def ev_path(e, lang):
    return PATHS[lang]['events'] + e['slug'] + '/'


def tr(d, lang):
    """Κείμενο στη γλώσσα, αλλιώς στην άλλη γλώσσα."""
    if not d:
        return ''
    if isinstance(d, str):
        return d
    return d.get(lang) or d.get('en' if lang == 'el' else 'el') or ''


# συμμετοχές: λίστα participants + ενότητες μελών με exhibition
PART = {e['slug']: list(dict.fromkeys(e.get('participants') or [])) for e in ALL_EX}
for _m in MEMBERS:
    for _s in _m.get('sections') or []:
        _ex = _s.get('exhibition')
        if _ex in PART and _m['slug'] not in PART[_ex]:
            PART[_ex].append(_m['slug'])


def member_exs(m):
    return [e for e in EXS if m['slug'] in PART.get(e['slug'], [])]


# ------------------------------------------------------------- βοηθητικά
used_images = set()


def up(src, cur):
    used_images.add(src)
    return rel('wp-content/uploads/' + src, cur)


def rel(target, cur):
    r = '../' * cur.count('/') + target
    return urllib.parse.quote(r or './', safe='/#?=&.:-_~%')


def link(href, cur):
    href = html.unescape(href)
    if '@' in href and not href.startswith(('http', 'mailto:')):
        href = 'mailto:' + href
    p = urllib.parse.urlparse(href)
    if p.netloc.endswith(DOMAIN):
        path = urllib.parse.unquote(p.path).lstrip('/')
        if '/wp-content/uploads/' in '/' + path:
            return up(path.split('wp-content/uploads/')[1], cur), False
        return rel(path + ('#' + p.fragment if p.fragment else ''), cur), False
    return href, p.scheme.startswith('http')


def fix_links(h, cur):
    def sub(m):
        url, ext = link(m.group(1), cur)
        return 'href="%s"%s' % (E(url), ' target="_blank" rel="noopener"' if ext else '')
    return re.sub(r'href="([^"]*)"', sub, h or '')


ICONS = {
    'facebook': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-8h2.7l.4-3.2h-3.1V7.8c0-.9.3-1.5 1.6-1.5h1.7V3.4c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.5-4 4.1v2.4H7.6V13h2.8v8z"/></svg>',
    'instagram': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" d="M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4z"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" d="M3 5h18v14H3z M3 6l9 7 9-7"/></svg>',
    'web': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path fill="none" stroke="currentColor" stroke-width="2" d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>',
}
FLAG_GR = '<svg viewBox="0 0 27 18" aria-hidden="true"><path fill="#0D5EAF" d="M0 0h27v18H0z"/><path stroke="#fff" stroke-width="2" d="M5 0v11M0 5h10m0-3h17M10 7h17M0 11h27m0 4H0"/></svg>'
FLAG_EN = '<svg viewBox="0 0 27 18" aria-hidden="true"><path fill="#B31942" d="M0 0h27v18H0z"/><path stroke="#fff" stroke-width="1.4" d="M0 2.1h27M0 4.8h27M0 7.6h27M0 10.4h27M0 13.2h27M0 15.9h27"/><path fill="#0A3161" d="M0 0h12v9.7H0z"/></svg>'


def kind(href):
    h = href.lower()
    if 'facebook' in h: return 'facebook'
    if 'instagram' in h: return 'instagram'
    if '@' in h: return 'mail'
    return 'web'


def social(hrefs, cls='social'):
    out = []
    for h in hrefs or []:
        k = kind(h)
        url = h if h.startswith(('http', 'mailto')) else ('mailto:' + h if '@' in h else 'https://' + h)
        out.append('<a class="ic ic-%s" href="%s" target="_blank" rel="noopener" aria-label="%s">%s</a>' % (k, E(url), k.capitalize(), ICONS[k]))
    return '<div class="%s">%s</div>' % (cls, ''.join(out)) if out else ''


def initials(name):
    parts = [p for p in re.split(r'[\s\-]+', name) if p]
    return ''.join(p[0] for p in parts[:2]).upper()


def portrait(m, lang, cur, cls='portrait'):
    if m.get('photo'):
        return '<img class="%s" src="%s" alt="%s" loading="lazy">' % (cls, up(m['photo'], cur), E(m[lang]['name']))
    return '<div class="%s initials" aria-hidden="true"><span>%s</span></div>' % (cls, E(initials(m[lang]['name'])))


slider_id = [0]


def gallery(items, cur, lang):
    slider_id[0] += 1
    slides = []
    for i, it in enumerate(items):
        cap = '<figcaption>%s</figcaption>' % fix_links(it['caption'], cur) if it.get('caption') else ''
        slides.append('<figure class="slide"%s><img src="%s" alt="" loading="lazy">%s</figure>' % ('' if i == 0 else ' hidden', up(it['src'], cur), cap))
    nums = ''.join('<button type="button" class="dot%s" data-i="%d" aria-label="%d">%d</button>' % (' on' if i == 0 else '', i, i + 1, i + 1) for i in range(len(items)))
    nav = ('<div class="slider-nav"><button type="button" class="prev" aria-label="%s">←</button><span class="dots">%s</span>'
           '<button type="button" class="next" aria-label="%s">→</button></div>' % (T[lang]['prev'], nums, T[lang]['next'])) if len(items) > 1 else ''
    return '<div class="slider" id="g%d">%s%s</div>' % (slider_id[0], ''.join(slides), nav)


def block(b, cur, lang):
    t = b['t']
    if t == 'h':
        return '<h%d class="h">%s</h%d>' % (b['level'], E(b['text']), b['level'])
    if t == 'rich':
        return '<div class="rich">%s</div>' % fix_links(b['html'], cur)
    if t == 'label':
        return '<p class="label">%s</p>' % '<br>'.join(E(x) for x in b['lines'])
    if t == 'img':
        return '<figure class="img"><img src="%s" alt="" loading="lazy"></figure>' % up(b['src'], cur)
    if t == 'video':
        return '<div class="video"><video controls preload="metadata" playsinline src="%s"></video></div>' % up(b['src'], cur)
    if t == 'button':
        url, ext = link(b['href'], cur)
        return '<p><a class="btn" href="%s"%s>%s</a></p>' % (E(url), ' target="_blank" rel="noopener"' if ext else '', E(b['text']))
    if t == 'links':
        return social(b['hrefs'])
    if t == 'gallery':
        return gallery(b['items'], cur, lang)
    if t == 'work':
        return ('<article class="work"><figure><img src="%s" alt="%s" loading="lazy"></figure>'
                '<div class="work-text"><h3>%s</h3><div class="rich">%s</div></div></article>'
                % (up(b['src'], cur), E(b['title']), E(b['title']), fix_links(b.get('html', ''), cur)))
    return ''


def blocks(bl, cur, lang):
    return '\n'.join(block(b, cur, lang) for b in bl or [])


def sec_blocks(s, lang):
    return s.get(lang) or s.get('en' if lang == 'el' else 'el') or []


def chips(e, lang):
    lab = lambda g: group_name(e['year']) if g == 'artinabox' else GROUPS[g][lang]
    return ''.join('<span class="chip">%s</span>' % E(lab(g)) for g in e.get('groups') or [] if g in GROUPS)


def ev_meta(e, lang):
    bits = [tr(e.get('dates'), lang), tr(e.get('venue'), lang)]
    if e.get('curator'):
        bits.append('%s: %s' % (T[lang]['curator'], tr(e['curator'], lang)))
    return ' · '.join(E(b) for b in bits if b)


def upcoming(e):
    d = str(e.get('date') or e['year'])
    return d >= TODAY[:len(d)]


# ------------------------------------------------------------- σκελετός
def page(lang, cur, title, body, active, other, transparent=True, desc=None):
    t = T[lang]
    items = []
    for i, key in enumerate(['home', 'about', 'founder', 'members', 'events']):
        cls = ' class="current"' if key == active else ''
        if key == 'members':
            sub = ''.join('<li><a href="%s">%s</a></li>' % (rel(member_path(m, lang), cur), E(m[lang]['name']))
                          for m in MEMBERS if m.get('status', 'active') == 'active')
            items.append('<li class="has-sub"><a%s href="%s">%s</a><button type="button" class="sub-toggle" aria-label="%s" aria-expanded="false">▾</button><ul class="sub">%s</ul></li>'
                         % (cls, rel(PATHS[lang]['members'], cur), t['menu'][i], t['menu'][i], sub))
        else:
            items.append('<li><a%s href="%s">%s</a></li>' % (cls, rel(PATHS[lang][key], cur), t['menu'][i]))
    en_href = rel(cur if lang == 'en' else other, cur)
    el_href = rel(cur if lang == 'el' else other, cur)
    langs = ('<li class="lang"><a href="%s" lang="en" aria-label="English">%s</a></li><li class="lang"><a href="%s" lang="el" aria-label="Ελληνικά">%s</a></li>'
             % (en_href, FLAG_EN, el_href, FLAG_GR))
    nav = '<ul class="menu">%s%s</ul>' % (''.join(items), langs)
    foot_nav = '<ul class="fmenu">%s%s</ul>' % (''.join(re.sub(r'<button.*?</ul>', '', x, flags=re.S) for x in items), langs)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} – {t['site']}</title>
<meta name="description" content="{E(desc or t['desc'])}">
<link rel="icon" href="{up(LOGO, cur)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,700;1,400&amp;family=Forum&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel('assets/style.css', cur)}">
<script src="{rel('assets/site.js', cur)}" defer></script>
</head>
<body class="{'over' if transparent else 'solid'}">
<a class="skip" href="#content">{t['skip']}</a>
<header class="site-header">
  <a class="logo" href="{rel(PATHS[lang]['home'], cur)}"><img src="{up(LOGO, cur)}" alt="Art in a Box" width="60" height="60"></a>
  <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="{t['menuBtn']}"><span></span><span></span><span></span></button>
  <nav id="nav" aria-label="{t['menuBtn']}">{nav}</nav>
</header>
<main id="content">
{body}
</main>
<footer class="site-footer">
  <nav aria-label="footer">{foot_nav}</nav>
  <a class="flogo" href="{rel(PATHS[lang]['home'], cur)}"><img src="{up(LOGO, cur)}" alt="Art in a Box" width="60" height="60"></a>
  {social([SOCIAL['facebook'], SOCIAL['instagram']], 'social small')}
  <p>{t['footer']}</p>
</footer>
</body>
</html>
'''


def hero(title, img, cur):
    return '<section class="page-hero" style="background-image:url(\'%s\')"><h1>%s</h1></section>' % (up(img, cur), E(title))


def write(path, content):
    fp = os.path.join(OUT, path, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf8').write(content)


def other_lang(lang):
    return 'en' if lang == 'el' else 'el'


# ------------------------------------------------------------- σελίδες
def ev_cover(e):
    """Αφίσα της έκθεσης, αλλιώς η πρώτη εικόνα έργου από τα μέλη που συμμετείχαν."""
    if e.get('image'):
        return e['image']
    for slug in PART.get(e['slug'], []):
        for s in (MBY.get(slug) or {}).get('sections') or []:
            if s.get('exhibition') == e['slug']:
                for b in s.get('el') or []:
                    if b['t'] in ('work', 'img'):
                        return b['src']
                    if b['t'] == 'gallery' and b['items']:
                        return b['items'][0]['src']
    return None


def ev_card(e, lang, cur, big=False):
    cov = ev_cover(e)
    img = ('<span class="ev-img" style="background-image:url(\'%s\')"></span>' % up(cov, cur)) if cov else \
          '<span class="ev-img ev-noimg"><span>%s</span></span>' % E(str(e['year']))
    soon = '<span class="soon">%s</span>' % T[lang]['upcoming'] if upcoming(e) else ''
    sub = '<span class="ev-sub">%s</span>' % E(tr(e.get('subtitle'), lang)) if e.get('subtitle') else ''
    return ('<a class="ev-card%s" href="%s" data-groups="%s">%s<span class="ev-body">%s%s<span class="ev-title">%s</span>'
            '<span class="ev-meta">%s</span><span class="chips">%s</span></span></a>'
            % (' big' if big else '', rel(ev_path(e, lang), cur), ' '.join(e.get('groups') or []), img, soon, sub,
               E(tr(e['title'], lang)), ev_meta(e, lang), chips(e, lang)))


def build_home(lang):
    cur = PATHS[lang]['home']
    b = PAGES['home'][lang]['blocks']
    H = lambda i: E(b[i]['text'])
    R = lambda i: fix_links(b[i]['html'], cur)
    other = PATHS[other_lang(lang)]['home']
    latest = EXS[0] if EXS else None
    ev = ''
    if latest:
        fb = ('<a class="ic ic-facebook ev-fb" href="%s" target="_blank" rel="noopener" aria-label="Facebook">%s</a>' % (E(latest['facebook']), ICONS['facebook'])) if latest.get('facebook') else ''
        txt = tr(latest.get('text'), lang)
        ev = f'''<section class="sec pink events">
  <h2 class="title">{H(14)}</h2><span class="divider"></span>
  <div class="event-wrap">{ev_card(latest, lang, cur, big=True)}{fb}</div>
  {('<div class="event-text rich">%s</div>' % fix_links(txt, cur)) if txt else ''}
  <p class="center"><a class="btn" href="{rel(PATHS[lang]['events'], cur)}">{T[lang]['allEvents']}</a></p>
</section>'''
    body = f'''
<section class="home-hero" style="background-image:url('{up(HERO['home'], cur)}')">
  <div class="inner">
    <h1>{H(0)}</h1>
    <p class="display">{H(1)}</p>
    <div class="hero-sub">{R(2)}</div>
    {block(b[3], cur, lang)}
  </div>
</section>
<section class="sec philosophy">
  <h2 class="title">{H(4)}</h2><span class="divider"></span>
  <div class="rich">{R(5)}</div>
</section>
<section class="sec pink quote">
  <svg class="qmark" viewBox="0 0 40 30" aria-hidden="true"><path fill="currentColor" d="M0 30V18C0 8 5 2 15 0l2 4c-5 2-8 5-8 10h7v16zm23 0V18c0-10 5-16 15-18l2 4c-5 2-8 5-8 10h7v16z"/></svg>
  <blockquote><p class="display q">{H(6)}</p>
  <footer><img src="{up(b[7]['src'], cur)}" alt="" width="60" height="60"><span>{R(8)}</span></footer></blockquote>
</section>
<section class="sec about-home">
  <div class="col text">
    <div class="eyebrow">{R(9)}</div>
    <h2 class="display">{H(10)}</h2>
    <div class="rich">{R(11)}</div>
    {block(b[12], cur, lang)}
  </div>
  <div class="col"><img src="{up(b[13]['src'], cur)}" alt="" loading="lazy"></div>
</section>
{ev}
<section class="contact" style="background-image:url('{up(HERO['contact'], cur)}')">
  <h2>{H(17)}</h2>
  <div class="rich">{R(18)}</div>
  {social(b[19]['hrefs'], 'social boxed')}
</section>'''
    write(cur, page(lang, cur, T[lang]['desc'], body, 'home', other, desc=T[lang]['desc']))


def build_about(lang):
    cur = PATHS[lang]['about']
    b = PAGES['about'][lang]['blocks']
    body = f'''{hero(b[0]['text'], HERO['about'], cur)}
<section class="sec two">
  <div class="col"><img src="{up(b[1]['src'], cur)}" alt="" loading="lazy"></div>
  <div class="col center"><h2 class="display">{E(b[2]['text'])}</h2></div>
</section>
<section class="sec pink"><div class="rich wide">{fix_links(b[3]['html'], cur)}</div></section>
<section class="sec media">{blocks(b[4:], cur, lang)}</section>'''
    write(cur, page(lang, cur, b[0]['text'], body, 'about', PATHS[other_lang(lang)]['about']))


def build_founder(lang):
    cur = PATHS[lang]['founder']
    b = PAGES['founder'][lang]['blocks']
    body = f'''{hero(b[0]['text'], HERO['founder'], cur)}
<section class="sec two">
  <div class="col"><img src="{up(b[1]['src'], cur)}" alt="{E(b[2]['text'])}" loading="lazy"></div>
  <div class="col">
    <h2 class="display">{E(b[2]['text'])}</h2>
    <div class="rich">{fix_links(b[3]['html'], cur)}</div>
    <img class="signature" src="{up(b[4]['src'], cur)}" alt="" loading="lazy">
    {block(b[5], cur, lang)}
  </div>
</section>
<section class="sec narrow">{blocks(b[6:], cur, lang)}</section>'''
    write(cur, page(lang, cur, b[0]['text'], body, 'founder', PATHS[other_lang(lang)]['founder']))


def ex_links(m, lang, cur):
    exs = member_exs(m)
    if not exs:
        return ''
    return '<ul class="ex-list">%s</ul>' % ''.join(
        '<li><a href="%s"><span class="y">%s</span> %s</a></li>' % (rel(ev_path(e, lang), cur), e['year'], E(tr(e['title'], lang))) for e in exs)


def build_members(lang):
    cur = PATHS[lang]['members']
    title = T[lang]['menu'][3]
    rows, former = [], []
    for m in MEMBERS:
        d = m[lang]
        href = rel(member_path(m, lang), cur)
        if m.get('status') == 'founder':
            continue
        if m.get('status', 'active') != 'active':
            years = '%s–%s' % (m.get('since') or '', m.get('until') or '')
            former.append('<li><a href="%s">%s<span class="fname">%s</span><span class="fyears">%s</span></a></li>'
                          % (href, portrait(m, lang, cur, 'thumb'), E(d['name']), years))
            continue
        quote = '<h3 class="mquote">"%s"</h3>' % E(d['quote']) if d.get('quote') else ''
        bio = '<div class="rich">%s</div>' % fix_links(d.get('bio'), cur) if d.get('bio') else ''
        rows.append(f'''<article class="member" id="{m['slug']}">
  <figure><a href="{href}" tabindex="-1">{portrait(m, lang, cur)}</a></figure>
  <div class="mtext"><h2 class="display"><a href="{href}">{E(d['name'])}</a></h2>{quote}{bio}{social(m.get('links'))}{ex_links(m, lang, cur)}<p><a class="btn" href="{href}">{T[lang]['more']}</a></p></div>
</article>''')
    fm = ('<section class="sec former"><h2 class="title">%s</h2><span class="divider"></span><ul class="former-list">%s</ul></section>'
          % (T[lang]['former'], ''.join(former))) if former else ''
    body = hero(title, HERO['members'], cur) + '<section class="sec members">' + '\n'.join(rows) + '</section>' + fm
    write(cur, page(lang, cur, title, body, 'members', PATHS[other_lang(lang)]['members']))


def build_member(m, lang):
    d = m[lang]
    cur = member_path(m, lang)
    other = member_path(m, other_lang(lang))
    title = d.get('pageTitle') or '%s – %s' % (d['name'], T[lang]['worksTitle'])
    secs = []
    for s in m.get('sections') or []:
        head = ''
        if s.get('exhibition') and s['exhibition'] in EXBY:
            e = EXBY[s['exhibition']]
            head = '<h2 class="sec-ex"><a href="%s"><span class="y">%s</span> %s</a></h2><p class="ev-meta">%s</p>' % (
                rel(ev_path(e, lang), cur), e['year'], E(tr(e['title'], lang)), ev_meta(e, lang))
        elif s.get('title') and tr(s['title'], lang):
            head = '<p class="label">%s</p>' % E(tr(s['title'], lang))
        secs.append('<section class="msec">%s%s</section>' % (head, blocks(sec_blocks(s, lang), cur, lang)))
    intro = ''
    if not m.get('sections'):  # χωρίς σελίδα έργων: φωτογραφία και βιογραφικό
        intro = '<div class="two m-intro"><div class="col">%s</div><div class="col">%s%s%s</div></div>' % (
            portrait(m, lang, cur), '<h3 class="mquote">"%s"</h3>' % E(d['quote']) if d.get('quote') else '',
            '<div class="rich">%s</div>' % fix_links(d.get('bio'), cur) if d.get('bio') else '', social(m.get('links')))
    site = '<p><a class="btn" href="%s" target="_blank" rel="noopener">%s</a></p>' % (E(m['website']), T[lang]['website']) if m.get('website') else ''
    parts = '<section class="msec"><h2 class="sec-ex">%s</h2>%s</section>' % (T[lang]['participations'], ex_links(m, lang, cur)) if member_exs(m) else ''
    body = f'''<section class="sec member-page">
<h1 class="ptitle">{E(title)}</h1>
{intro}
{''.join(secs)}
{parts}
{site}
</section>'''
    write(cur, page(lang, cur, d['name'], body, 'members', other, transparent=False))


def build_events(lang):
    cur = PATHS[lang]['events']
    t = T[lang]
    years, out = [], []
    for e in EXS:
        if e['year'] not in years:
            if years:
                out.append('</div>')
            years.append(e['year'])
            out.append('<h2 class="year">%s</h2><div class="ev-grid">' % e['year'])
        out.append(ev_card(e, lang, cur))
    if years:
        out.append('</div>')
    filt = '<div class="filters" role="group"><button type="button" class="on" data-f="">%s</button>%s</div>' % (
        t['all'], ''.join('<button type="button" data-f="%s">%s</button>' % (g, E(v[lang])) for g, v in GROUPS.items()))
    body = hero(t['events'], HERO['events'], cur) + '<section class="sec events-list">%s%s</section>' % (filt, ''.join(out))
    write(cur, page(lang, cur, t['events'], body, 'events', PATHS[other_lang(lang)]['events']))


def build_event(e, lang):
    cur = ev_path(e, lang)
    t = T[lang]
    people, works = [], []
    for slug in PART.get(e['slug'], []):
        m = MBY.get(slug)
        if not m:
            continue
        href = rel(member_path(m, lang), cur)
        people.append('<li><a href="%s">%s<span>%s</span></a></li>' % (href, portrait(m, lang, cur, 'thumb'), E(m[lang]['name'])))
        for s in m.get('sections') or []:
            if s.get('exhibition') == e['slug']:
                works.append('<section class="msec"><h3 class="by"><a href="%s">%s</a></h3>%s</section>' % (href, E(m[lang]['name']), blocks(sec_blocks(s, lang), cur, lang)))
    img = '<figure class="ev-poster"><img src="%s" alt="" loading="lazy"></figure>' % up(e['image'], cur) if e.get('image') else ''
    fb = social([e['facebook']]) if e.get('facebook') else ''
    sub = '<p class="ev-sub">%s</p>' % E(tr(e.get('subtitle'), lang)) if e.get('subtitle') else ''
    txt = tr(e.get('text'), lang)
    text = '<div class="rich">%s</div>' % fix_links(txt, cur) if txt else ''
    gal = gallery(e['gallery'], cur, lang) if e.get('gallery') else ''
    ppl = ('<h2 class="sec-ex">%s</h2><ul class="people">%s</ul>' % (t['participants'], ''.join(people))) if people else ''
    wks = ('<h2 class="sec-ex">%s</h2>' % t['works'] + ''.join(works)) if works else ''
    body = f'''<section class="sec event-page">
<p class="crumb"><a href="{rel(PATHS[lang]['events'], cur)}">← {t['events']}</a></p>
{sub}<h1 class="ptitle">{E(tr(e['title'], lang))}</h1>
<p class="ev-meta">{ev_meta(e, lang)}</p><div class="chips">{chips(e, lang)}</div>
{img}{text}{fb}{gal}
{ppl}
{wks}
</section>'''
    write(cur, page(lang, cur, tr(e['title'], lang), body, 'events', ev_path(e, other_lang(lang)), transparent=False))


# ------------------------------------------------------------- ελλείψεις
def report():
    L = ['# Ελλείψεις υλικού', '', 'Παράγεται αυτόματα από το `tools/build.py` (%s).' % TODAY, '', '## Μέλη', '']
    for m in MEMBERS:
        if m.get('status', 'active') != 'active':
            continue
        miss = []
        if not m.get('photo'): miss.append('φωτογραφία')
        if not m['el'].get('bio'): miss.append('βιογραφικό (ελ)')
        if not m['en'].get('bio'): miss.append('βιογραφικό (en)')
        if not m.get('sections'): miss.append('έργα')
        if not member_exs(m): miss.append('καμία καταγεγραμμένη συμμετοχή σε δράση')
        if miss:
            L.append('- **%s**: %s' % (m['el']['name'], ', '.join(miss)))
    L += ['', '## Εκθέσεις / δράσεις', '']
    for e in sorted(ALL_EX, key=lambda e: str(e.get('date') or e['year']), reverse=True):
        miss = []
        if e.get('draft'): miss.append('ΠΡΟΧΕΙΡΟ (δεν δημοσιεύεται)')
        for k, lab in (('venue', 'χώρος'), ('text', 'κείμενο')):
            for lg in LANGS:
                if not (e.get(k) or {}).get(lg):
                    miss.append('%s (%s)' % (lab, lg))
        if not e.get('date'): miss.append('ακριβής ημερομηνία')
        if not e.get('image'): miss.append('αφίσα/φωτογραφία')
        noworks = [MBY[s]['el']['name'] for s in PART.get(e['slug'], []) if s in MBY and not any(x.get('exhibition') == e['slug'] for x in MBY[s].get('sections') or [])]
        if noworks: miss.append('χωρίς έργα: ' + ', '.join(noworks))
        if not PART.get(e['slug']): miss.append('λίστα συμμετεχόντων')
        L.append('- **%s %s**: %s' % (e['year'], tr(e['title'], 'el'), '; '.join(miss) if miss else 'πλήρες ✓'))
    open(os.path.join(ROOT, 'ΕΛΛΕΙΨΕΙΣ.md'), 'w', encoding='utf8').write('\n'.join(L) + '\n')


# ------------------------------------------------------------- εικόνες
def copy_images():
    n = 0
    for src in sorted(used_images):
        s = os.path.join(SRC_UP, src)
        d = os.path.join(OUT, 'wp-content', 'uploads', src)
        if not os.path.exists(s):
            print('ΛΕΙΠΕΙ ΕΙΚΟΝΑ:', src); continue
        if os.path.exists(d) and os.path.getmtime(d) >= os.path.getmtime(s):
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        ext = src.lower().rsplit('.', 1)[-1]
        if ext in ('jpg', 'jpeg', 'png', 'webp') and Image.open(s).width > MAXW:
            im = Image.open(s)
            im.thumbnail((MAXW, MAXW * 4))
            if ext in ('jpg', 'jpeg'):
                im.convert('RGB').save(d, quality=82, optimize=True, progressive=True)
            else:
                im.save(d, optimize=True)
        else:
            shutil.copy2(s, d)
        n += 1
    print('εικόνες/αρχεία:', len(used_images), '(ενημερώθηκαν', n, ')')


def clean_pages():
    """Σβήνει τις παλιές σελίδες (όχι τις εικόνες) ώστε να μη μένουν ορφανές."""
    for r, _, fs in os.walk(OUT):
        if os.sep + 'wp-content' in r:
            continue
        for f in fs:
            if f == 'index.html':
                os.remove(os.path.join(r, f))


NOT_FOUND = """<!doctype html><html lang="el"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Δεν βρέθηκε – Ars in Arca</title>
<script>(function(){var p=location.pathname,q=location.search+location.hash,n=null;
var d=decodeURI(p);
if(/^\/docs(\/|$)/.test(d))n=d.replace(/^\/docs/,'')||'/';
else if(/^\/site-v2(\/|$)/.test(d))n=d.replace(/^\/site-v2/,'/v2');
if(n&&n!==d)location.replace(encodeURI(n)+q);})();</script>
<style>body{font-family:system-ui,sans-serif;text-align:center;padding:12vh 1.5rem;color:#333}a{color:#C61274}</style>
<h1>Η σελίδα δεν βρέθηκε</h1><p>Page not found.</p>
<p><a href="/">Αρχική</a> · <a href="/v2/">Ars in Arca</a></p></html>
"""


def main():
    clean_pages()
    for lang in LANGS:
        build_home(lang); build_about(lang); build_founder(lang); build_members(lang); build_events(lang)
        for m in MEMBERS:
            if m.get('status') != 'founder':
                build_member(m, lang)
        for e in EXS:
            build_event(e, lang)
    write('en/', '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=home-en/index.html"><link rel="canonical" href="https://arsinarca.com/en/home-en/"><a href="home-en/index.html">English</a>')
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    for f in ('style.css', 'site.js'):
        shutil.copy2(os.path.join(ROOT, 'src', f), os.path.join(OUT, 'assets', f))
    open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    # 404: παλιές διευθύνσεις /docs/... και /site-v2/... (από την πρώτη δημοσίευση) -> σωστή θέση
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf8').write(NOT_FOUND)
    copy_images()
    report()
    print('σελίδες:', len([1 for r, _, fs in os.walk(OUT) for f in fs if f == 'index.html']),
          '· μέλη:', len(MEMBERS), '· εκθέσεις:', len(EXS), '(+%d πρόχειρες)' % (len(ALL_EX) - len(EXS)))


if __name__ == '__main__':
    main()
