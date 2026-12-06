"""Χτίζει το στατικό site του arsinarca.com στον φάκελο docs/ από το data/site.json.

    python3 tools/build.py

Οι διευθύνσεις (URLs) είναι ίδιες με του παλιού WordPress site, ώστε να μη
σπάσει κανένας σύνδεσμος. Οι εικόνες μπαίνουν στο docs/wp-content/uploads/.
"""
import json, os, re, shutil, html, urllib.parse
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs')
SRC_UP = os.path.join(ROOT, '_export', 'uploads')
SITE = json.load(open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf8'))
DOMAIN = 'arsinarca.com'
MAXW = 1920

E = html.escape

# ---------------------------------------------------------------- διαδρομές
PATHS = {
    'el': {'home': '', 'about': 'σχετικά-με-εμάς/', 'founder': 'διονυσοπούλου-ελισσάβετ/', 'members': 'μέλη/'},
    'en': {'home': 'en/home-en/', 'about': 'en/about/', 'founder': 'en/elizabeth-dionyssopoulou/', 'members': 'en/team-members/'},
}
HERO = {
    'home': '2025/02/thumbnail.jpg',
    'about': '2026/09/0-02-05-a63ded5087b37a98f4060bf924a2d449fda6835d958eb7c5a30d52c9fbf0231d_71fb5d8e0801bb53-e1788790278770.jpg',
    'founder': '2026/09/0-02-05-a5d7691a701928d1d41c8921de50e784006bff4366b940076292617746d89e83_6ac4ea9d2715c2ad.jpg',
    'members': '2026/09/0-02-05-72df2d65d6abcee42c270b7e5b02f84d4347186a631c5b358d5824a3df5c3eab_40cecbd394707ee4.jpg',
    'events': '2026/09/FB-cover-2026-teliko-τελικο-scaled.png',
    'contact': '2021/11/footer-hero-big.jpg',
}
LOGO = '2025/02/cropped-logo-e1740239877154.jpg'
T = {
    'el': {'menu': ['Αρχική', 'Σχετικά με Εμάς', 'Η Ψυχή της Ομάδας', 'Μέλη Ομάδας'], 'more': 'Περισσότερα',
           'skip': 'Μετάβαση στο περιεχόμενο', 'site': 'ArsInArca', 'footer': 'Art in a Box gr',
           'prev': 'Προηγούμενο', 'next': 'Επόμενο', 'menuBtn': 'Μενού',
           'desc': 'Ψυχογεωγραφία και Εικαστικές Αναπαραστάσεις του δημόσιου χώρου'},
    'en': {'menu': ['Home', 'About', 'The Heart of the Team', 'Team Members'], 'more': 'Read More',
           'skip': 'Skip to content', 'site': 'ArsInArca', 'footer': 'Art in a Box gr',
           'prev': 'Previous', 'next': 'Next', 'menuBtn': 'Menu',
           'desc': 'Psychogeography and Visual Representations of Public Space'},
}
MEMBER_SITE = {'elina-kechagiadaki': 'https://ekehayedaki.com/', 'athanasios-beroutsos': 'https://www.beroutsos.gr/',
               'nikos-lampropoulos': 'https://www.nikosmine.com/'}
SOCIAL = {'facebook': 'https://www.facebook.com/groups/4151988291507275/', 'instagram': 'https://www.instagram.com/artinabox.gr/'}

# ------------------------------------------------------------- βοηθητικά
used_images = set()


def up(src, cur):
    """URL εικόνας από uploads, σχετικό με την τρέχουσα σελίδα."""
    used_images.add(src)
    return rel('wp-content/uploads/' + src, cur)


def rel(target, cur):
    """Σχετικός σύνδεσμος από τη σελίδα cur (π.χ. 'μέλη/') προς target."""
    depth = cur.count('/')
    r = '../' * depth + target
    return urllib.parse.quote(r or './', safe='/#?=&.:-_~%')


def link(href, cur):
    """Μετατρέπει έναν σύνδεσμο: τα arsinarca.com γίνονται σχετικά. Επιστρέφει (url, εξωτερικός)."""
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
    return re.sub(r'href="([^"]*)"', sub, h)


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
    for h in hrefs:
        k = kind(h)
        url = h if h.startswith('http') or h.startswith('mailto') else ('mailto:' + h if '@' in h else 'https://' + h)
        out.append('<a class="ic ic-%s" href="%s" target="_blank" rel="noopener" aria-label="%s">%s</a>'
                   % (k, E(url), k.capitalize(), ICONS[k]))
    return '<div class="%s">%s</div>' % (cls, ''.join(out))


slider_id = [0]


def gallery(items, cur, lang):
    slider_id[0] += 1
    sid = 'g%d' % slider_id[0]
    slides = []
    for i, it in enumerate(items):
        cap = '<figcaption>%s</figcaption>' % fix_links(it['caption'], cur) if it.get('caption') else ''
        slides.append('<figure class="slide"%s><img src="%s" alt="" loading="lazy">%s</figure>'
                      % ('' if i == 0 else ' hidden', up(it['src'], cur), cap))
    nums = ''.join('<button type="button" class="dot%s" data-i="%d" aria-label="%d">%d</button>'
                   % (' on' if i == 0 else '', i, i + 1, i + 1) for i in range(len(items)))
    return ('<div class="slider" id="%s">%s<div class="slider-nav"><button type="button" class="prev" aria-label="%s">←</button>'
            '<span class="dots">%s</span><button type="button" class="next" aria-label="%s">→</button></div></div>'
            % (sid, ''.join(slides), T[lang]['prev'], nums, T[lang]['next']))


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
                % (up(b['src'], cur), E(b['title']), E(b['title']), fix_links(b['html'], cur)))
    return ''


def blocks(bl, cur, lang):
    return '\n'.join(block(b, cur, lang) for b in bl)


def member_href(m, lang, cur):
    if m.get('hasPage'):
        return rel(m[lang]['path'], cur)
    if m['slug'] in MEMBER_SITE:
        return MEMBER_SITE[m['slug']]
    return rel(PATHS[lang]['members'] + '#' + m['slug'], cur)


# ------------------------------------------------------------- σκελετός
def page(lang, cur, title, body, active, other, transparent=True, desc=None):
    t = T[lang]
    items = []
    for i, key in enumerate(['home', 'about', 'founder', 'members']):
        cls = ' class="current"' if key == active else ''
        if key == 'members':
            sub = ''.join('<li><a href="%s">%s</a></li>' % (E(member_href(m, lang, cur)), E(m['menu'][lang])) for m in SITE['members'])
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


# ------------------------------------------------------------- σελίδες
def build_home(lang):
    cur = PATHS[lang]['home']
    b = SITE['pages']['home'][lang]['blocks']
    H = lambda i: E(b[i]['text'])
    R = lambda i: fix_links(b[i]['html'], cur)
    other = PATHS['en' if lang == 'el' else 'el']['home']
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
<section class="sec pink events">
  <h2 class="title">{H(14)}</h2><span class="divider"></span>
  <a class="event-card" href="{E(b[15]['hrefs'][0])}" target="_blank" rel="noopener" style="background-image:url('{up(HERO['events'], cur)}')"><span class="ic ic-facebook">{ICONS['facebook']}</span><span class="sr">Facebook event</span></a>
  <div class="event-text rich">{R(16)}</div>
</section>
<section class="contact" style="background-image:url('{up(HERO['contact'], cur)}')">
  <h2>{H(17)}</h2>
  <div class="rich">{R(18)}</div>
  {social(b[19]['hrefs'], 'social boxed')}
</section>'''
    write(cur, page(lang, cur, T[lang]['desc'], body, 'home', other, desc=T[lang]['desc']))


def build_about(lang):
    cur = PATHS[lang]['about']
    b = SITE['pages']['about'][lang]['blocks']
    other = PATHS['en' if lang == 'el' else 'el']['about']
    rest = blocks(b[4:], cur, lang)
    body = f'''{hero(b[0]['text'], HERO['about'], cur)}
<section class="sec two">
  <div class="col"><img src="{up(b[1]['src'], cur)}" alt="" loading="lazy"></div>
  <div class="col center"><h2 class="display">{E(b[2]['text'])}</h2></div>
</section>
<section class="sec pink"><div class="rich wide">{fix_links(b[3]['html'], cur)}</div></section>
<section class="sec media">{rest}</section>'''
    write(cur, page(lang, cur, b[0]['text'], body, 'about', other))


def build_founder(lang):
    cur = PATHS[lang]['founder']
    b = SITE['pages']['founder'][lang]['blocks']
    other = PATHS['en' if lang == 'el' else 'el']['founder']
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
    write(cur, page(lang, cur, b[0]['text'], body, 'founder', other))


def build_members(lang):
    cur = PATHS[lang]['members']
    other = PATHS['en' if lang == 'el' else 'el']['members']
    title = T[lang]['menu'][3]
    rows = []
    for m in SITE['members']:
        d = m[lang]
        photo = up(m['photo'], cur) if m['photo'] else up('2021/11/service-3.jpg', cur)
        more = ''
        if m.get('hasPage'):
            more = '<p><a class="btn" href="%s">%s</a></p>' % (E(rel(d['path'], cur)), T[lang]['more'])
        quote = '<h3 class="mquote">"%s"</h3>' % E(d['quote']) if d['quote'] else ''
        links = social(m['links']) if m['links'] else ''
        rows.append(f'''<article class="member" id="{m['slug']}">
  <figure><img src="{photo}" alt="{E(d['name'])}" loading="lazy"></figure>
  <div class="mtext"><h2 class="display">{E(d['name'])}</h2>{quote}<div class="rich">{fix_links(d['bio'], cur)}</div>{links}{more}</div>
</article>''')
    body = hero(title, HERO['members'], cur) + '<section class="sec members">' + '\n'.join(rows) + '</section>'
    write(cur, page(lang, cur, title, body, 'members', other))


def build_member(m, lang):
    d = m[lang]
    cur = d['path']
    o = 'en' if lang == 'el' else 'el'
    other = m[o].get('path', PATHS[o]['members'])
    title = d.get('pageTitle') or d['name']
    body = f'''<section class="sec member-page">
<h1 class="ptitle">{E(title)}</h1>
{blocks(d['blocks'], cur, lang)}
</section>'''
    write(cur, page(lang, cur, d['name'], body, 'members', other, transparent=False))


# ------------------------------------------------------------- εικόνες
def copy_images():
    n = 0
    for src in sorted(used_images):
        s = os.path.join(SRC_UP, src)
        d = os.path.join(OUT, 'wp-content', 'uploads', src)
        if not os.path.exists(s):
            print('ΛΕΙΠΕΙ', src); continue
        if os.path.exists(d) and os.path.getmtime(d) >= os.path.getmtime(s):
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        ext = src.lower().rsplit('.', 1)[-1]
        if ext in ('jpg', 'jpeg', 'png', 'webp'):
            im = Image.open(s)
            if im.width > MAXW:
                im.thumbnail((MAXW, MAXW * 4))
                if ext in ('jpg', 'jpeg'):
                    im.convert('RGB').save(d, quality=82, optimize=True, progressive=True)
                else:
                    im.save(d, optimize=True)
            else:
                shutil.copy2(s, d)
        else:
            shutil.copy2(s, d)
        n += 1
    print('εικόνες/αρχεία:', len(used_images), '(νέα', n, ')')


# ------------------------------------------------------------- κύριο
def main():
    # ονόματα στο μενού (όπως στο παλιό μενού)
    for m in SITE['members']:
        m['menu'] = {'el': m['el']['name'], 'en': m['en']['name']}
    for lang in ('el', 'en'):
        build_home(lang); build_about(lang); build_founder(lang); build_members(lang)
        for m in SITE['members']:
            if m.get('hasPage'):
                build_member(m, lang)
    # /en/ -> /en/home-en/
    write('en/', '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=home-en/index.html"><link rel="canonical" href="https://arsinarca.com/en/home-en/"><a href="home-en/index.html">English</a>')
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    for f in ('style.css', 'site.js'):
        shutil.copy2(os.path.join(ROOT, 'src', f), os.path.join(OUT, 'assets', f))
    open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    copy_images()
    print('σελίδες:', len([1 for r, _, fs in os.walk(OUT) for f in fs if f == 'index.html']))


if __name__ == '__main__':
    main()
