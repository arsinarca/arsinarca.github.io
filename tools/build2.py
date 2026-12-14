"""Ars in Arca — v2: η πόλη από κουτιά.

    python3 tools/build2.py            ->  site-v2/

Διαβάζει τα ίδια δεδομένα με το v1 (data/*.yaml) μέσω του tools/build.py.
Το v1 (docs/) δεν αγγίζεται. Οι πρόχειρες εκθέσεις (draft) εμφανίζονται εδώ ως «πρόταση».
"""
import os, sys, re, json, html, hashlib, shutil, urllib.parse
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # δεδομένα, συμμετοχές, ονόματα ομάδας

ROOT = B.ROOT
OUT = os.path.join(ROOT, 'site-v2')
SRC2 = os.path.join(ROOT, 'src2')
E = html.escape
LANGS = ('el', 'en')

P = {'el': {'home': '', 'group': 'group/', 'artists': 'artists/', 'events': 'events/'},
     'en': {'home': 'en/', 'group': 'en/group/', 'artists': 'en/artists/', 'events': 'en/events/'}}
T = {
    'el': {'group': 'Η ομάδα', 'artists': 'Καλλιτέχνες', 'events': 'Δράσεις', 'other': 'EN',
           'lede': 'Μια πόλη από κουτιά. Κάθε μέλος, ένα κουτί· κάθε δράση, μια διαδρομή ανάμεσά τους.',
           'city': 'Πόλη', 'time': 'Χρόνος', 'archive': 'Αρχείο', 'hint': 'σύρε · zoom · πάτα ένα κουτί',
           'loading': 'φόρτωση', 'open': 'Σελίδα καλλιτέχνη →', 'work1': 'έργο', 'route1': 'δράση', 'close': 'Κλείσιμο', 'works': 'έργα', 'routes': 'δράσεις',
           'since': 'από', 'proposal': 'πρόταση', 'formerly': 'πρώην Art in a Box', 'participants': 'Συμμετέχουν',
           'participations': 'Διαδρομές', 'allEvents': 'Όλες οι δράσεις', 'website': 'Ιστοσελίδα', 'former': 'Προηγούμενα μέλη',
           'skip': 'Μετάβαση στο περιεχόμενο', 'curator': 'Επιμέλεια', 'more': 'Η ομάδα →', 'next': 'Επόμενος σταθμός',
           'see': 'Δες την πρόταση →', 'draftNote': 'Πρόταση · σε εξέλιξη', 'founder': 'Ιδρύτρια', 'prevEv': 'Προηγούμενη δράση', 'nextEv': 'Επόμενη δράση', 'allEv': 'Όλες οι δράσεις', 'fromShow': 'Από την έκθεση', 'names': 'Τα ονόματα της ομάδας',
           'noWorks': 'Τα έργα έρχονται σύντομα.', 'members': 'Τα μέλη', 'video': 'Βίντεο'},
    'en': {'group': 'The group', 'artists': 'Artists', 'events': 'Events', 'other': 'ΕΛ',
           'lede': 'A city of boxes. Each member a box; each event a route between them.',
           'city': 'City', 'time': 'Time', 'archive': 'Archive', 'hint': 'drag · zoom · tap a box',
           'loading': 'loading', 'open': 'Artist page →', 'work1': 'work', 'route1': 'event', 'close': 'Close', 'works': 'works', 'routes': 'events',
           'since': 'since', 'proposal': 'proposal', 'formerly': 'formerly Art in a Box', 'participants': 'Participants',
           'participations': 'Routes', 'allEvents': 'All events', 'website': 'Website', 'former': 'Former members',
           'skip': 'Skip to content', 'curator': 'Curated by', 'more': 'The group →', 'next': 'Next station',
           'see': 'See the proposal →', 'draftNote': 'Proposal · in progress', 'founder': 'Founder', 'prevEv': 'Previous event', 'nextEv': 'Next event', 'allEv': 'All events', 'fromShow': 'From the exhibition', 'names': 'The names of the group',
           'noWorks': 'Works coming soon.', 'members': 'Members', 'video': 'Video'},
}
MARK = ('<svg viewBox="0 0 30 30" aria-hidden="true"><path d="M3 11 15 5l12 6v13l-12 6-12-6z" fill="none" stroke="currentColor" stroke-width="2"/>'
        '<path d="M3 11l12 6 12-6M15 17v13" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15 5 9 2" stroke="#ff2e93" stroke-width="2.4"/></svg>')
ICON = {
    'instagram': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    'facebook': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-8h2.7l.4-3.2h-3.1V7.8c0-.9.3-1.5 1.6-1.5h1.7V3.4c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.5-4 4.1v2.4H7.6V13h2.8v8z"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18v14H3zM3 6l9 7 9-7" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    'web': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
}

# ------------------------------------------------------------- δεδομένα
EXS = sorted((e for e in B.ALL_EX if not e.get('draft') or B.tr(e.get('text'), 'el')), key=lambda e: (str(e.get('date') or e['year']), e['slug']))   # χρονολογικά, μαζί με τις προτάσεις
MEMBERS = B.MEMBERS


def _swap_v2(o, mp):
    """v2_images: {παλιά εικόνα: νέα} — στο v2 μπαίνουν καθαρότερες εικόνες, το v1 μένει όπως ήταν."""
    if isinstance(o, dict):
        return {k: (mp.get(v, v) if isinstance(v, str) else _swap_v2(v, mp)) for k, v in o.items()}
    if isinstance(o, list):
        return [_swap_v2(v, mp) for v in o]
    return o


for _i, _m in enumerate(MEMBERS):
    if _m.get('v2_images'):
        MEMBERS[_i] = _swap_v2(_m, _m['v2_images'])
B.MBY.update({m['slug']: m for m in MEMBERS})
tr = B.tr


def rel(target, cur):
    r = '../' * cur.count('/') + target
    return urllib.parse.quote(r or './', safe='/#?=&.:-_~%')


def apath(m, lang):
    if m.get('status') == 'founder':
        return P[lang]['group'] + '#founder'
    return P[lang]['artists'] + m['slug'] + '/'


def epath(e, lang):
    return P[lang]['events'] + e['slug'] + '/'


def exs_of(m):
    return [e for e in EXS if m['slug'] in B.PART.get(e['slug'], [])]


# ------------------------------------------------------------- εικόνες
media = {}  # (src, size) -> όνομα


def img(src, size, cur):
    if not src:
        return ''
    key = (src, size)
    if key not in media:
        h = hashlib.sha1(src.encode('utf8')).hexdigest()[:12]
        ext = 'png' if src.lower().endswith('.png') and size == 'l' else 'jpg'
        media[key] = 'media/%s-%s.%s' % (h, size, ext)
    return rel(media[key], cur)


SIZES = {'t': 520, 'm': 1100, 'l': 2000}
_uri = {}


def data_uri(src, size=360):
    """Μικρή εικόνα ενσωματωμένη στη σελίδα (data URI): έτσι η 3D σκηνή δουλεύει
    και όταν το site ανοίγει απευθείας από τον δίσκο (file://), όπου ο browser
    απαγορεύει στο WebGL να διαβάσει εξωτερικές εικόνες."""
    if src in _uri:
        return _uri[src]
    import io, base64
    p = os.path.join(B.SRC_UP, src)
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGB')
    im.thumbnail((size, size))
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=72, optimize=True)
    _uri[src] = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    return _uri[src]


def write_media():
    n = 0
    for (src, size), name in media.items():
        s = os.path.join(B.SRC_UP, src)
        d = os.path.join(OUT, name)
        if not os.path.exists(s):
            print('ΛΕΙΠΕΙ:', src); continue
        if os.path.exists(d) and os.path.getsize(d) > 0:
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        im = Image.open(s)
        im.thumbnail((SIZES[size], SIZES[size]))
        if d.endswith('.png'):
            im.save(d, optimize=True)
        else:
            im.convert('RGB').save(d, quality=80 if size != 'l' else 84, optimize=True, progressive=True)
        n += 1
    print('εικόνες:', len(media), '(νέες', n, ')')


# ------------------------------------------------------------- έργα
def works_of(m, lang):
    secs = []
    for s in m.get('sections') or []:
        if s.get('only') == 'v1':   # μόνο στο αντίγραφο του παλιού site
            continue
        items = []
        hide = set(s.get('hide_v2') or [])   # hide_v2: εικόνες που στο v2 εμφανίζονται σε άλλη ενότητα
        for b in B.sec_blocks(s, lang):
            if b.get('src') in hide:
                continue
            if b['t'] == 'work':
                items.append({'src': b['src'], 'title': b['title'], 'html': b.get('html', ''), 'link': b.get('link')})
            elif b['t'] == 'gallery':
                for it in b['items']:
                    if it.get('src') in hide:
                        continue
                    cap = it.get('caption') or ''
                    t = re.search(r'<strong>(.*?)</strong>', cap)
                    items.append({'src': it['src'], 'title': html.unescape(re.sub('<[^>]+>', '', t.group(1))) if t else '',
                                  'html': re.sub(r'<strong>.*?</strong>(<br>)?', '', cap, count=1) if t else cap})
            elif b['t'] == 'img':
                items.append({'src': b['src'], 'title': '', 'html': ''})
        texts = [b['html'] for b in B.sec_blocks(s, lang) if b['t'] == 'rich']
        ex = B.EXBY.get(s.get('exhibition')) or next((e for e in EXS if e['slug'] == s.get('exhibition')), None)
        secs.append({'ex': ex, 'title': tr(s.get('title'), lang), 'items': items, 'texts': texts})
    return secs


def n_works(m):
    """Έργα στις δράσεις της ομάδας μόνο (όχι τα «άλλα έργα»). Ένα έργο με πολλές φωτογραφίες μετράει μία φορά:
    σε κάθε δράση μετράμε τους διαφορετικούς τίτλους· αν δεν υπάρχει κανένας τίτλος, κάθε εικόνα είναι ένα έργο."""
    n = 0
    for s in works_of(m, 'el'):
        if not s['ex']:
            continue
        titles = {it['title'].strip() for it in s['items'] if it['title'].strip()}
        n += len(titles) if titles else len(s['items'])
    return n


def first_img(m):
    if m.get('cover'):   # cover: εικόνα για το κουτί/μικρογραφία (αλλιώς το πρώτο έργο)
        return m['cover']
    for s in works_of(m, 'el'):
        for it in s['items']:
            return it['src']
    return m.get('photo')


def initials(m, lang):
    return B.initials(m[lang]['name'])


def surname(m, lang='el'):
    """Το επώνυμο όπως εμφανίζεται στο όνομα (πεδία sort / sort_en, αλλιώς η τελευταία λέξη)."""
    name = m[lang]['name']
    k = m.get('sort' if lang == 'el' else 'sort_en')
    return k if k and k in name else name.split()[-1]


def abc(m, lang='el'):
    """Αλφαβητική σειρά κατά επώνυμο, χωρίς τόνους."""
    import unicodedata
    k = m.get('sort' if lang == 'el' else 'sort_en') or m[lang]['name'].split()[-1]
    k = ''.join(c for c in unicodedata.normalize('NFD', k) if unicodedata.category(c) != 'Mn').upper()
    return (k, m[lang]['name'])


def lnk(it, lang):
    """Σύνδεσμος έργου (π.χ. προβολή AR): πεδίο link στο έργο, μέσα στο data/members/*.yaml."""
    u = it.get('link')
    if not u:
        return ''
    lab = it.get('linkLabel') or ('Δες το έργο σε AR →' if lang == 'el' else 'View the work in AR →')
    return '<a class="w-link" href="%s" target="_blank" rel="noopener">%s</a>' % (E(u), E(lab))


def cap(h):
    """Λεζάντα έργου: όλο το κείμενο, χωρίς κόψιμο, με τις αλλαγές παραγράφου/γραμμής ως <br>."""
    if not h:
        return ''
    parts = re.split(r'(?i)</p\s*>|<br\s*/?>', h)
    lines = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip() for x in parts]
    return '<br>'.join(E(x) for x in lines if x)


def plain(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def strip_links(h, cur):
    """Σύνδεσμοι προς το παλιό arsinarca.com γίνονται σχετικοί προς το v2 όπου γίνεται."""
    def sub(mm):
        href = html.unescape(mm.group(1))
        if '@' in href and not href.startswith(('http', 'mailto:')):
            href = 'mailto:' + href
        if 'arsinarca.com' in href:
            return 'href="%s"' % rel('', cur)
        ext = href.startswith('http')
        return 'href="%s"%s' % (E(href), ' target="_blank" rel="noopener"' if ext else '')
    return re.sub(r'href="([^"]*)"', sub, h or '')


def social(hrefs):
    out = []
    for h in hrefs or []:
        k = B.kind(h)
        url = h if h.startswith(('http', 'mailto')) else ('mailto:' + h if '@' in h else 'https://' + h)
        label = {'instagram': 'Instagram', 'facebook': 'Facebook', 'mail': 'Email', 'web': 'Web'}[k]
        out.append('<a href="%s" target="_blank" rel="noopener">%s%s</a>' % (E(url), ICON[k], label))
    return '<div class="links">%s</div>' % ''.join(out) if out else ''


# ------------------------------------------------------------- σκελετός
def page(lang, cur, title, body, active, other, night=False, extra_head='', scripts=''):
    t = T[lang]
    nav = ''.join('<a href="%s"%s>%s</a>' % (rel(P[lang][k], cur), ' aria-current="page"' if k == active else '', t[k])
                  for k in ('group', 'artists', 'events'))
    nav += '<a class="lang" href="%s" lang="%s">%s</a>' % (rel(other, cur), 'en' if lang == 'el' else 'el', t['other'])
    name = B.group_name(2027)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="theme-color" content="{'#120b10' if night else '#d6b88d'}">
<meta name="description" content="{E(t['lede'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Commissioner:FLAR,VOLM,wght@0..100,0..100,300..900&amp;family=JetBrains+Mono:wght@400;600&amp;family=Piazzolla:ital,wght@1,400;1,500&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel('assets/style.css', cur)}">
<link rel="icon" href="{rel('favicon.ico', cur)}" sizes="any">
<link rel="icon" type="image/svg+xml" href="{rel('assets/favicon.svg', cur)}">
<link rel="apple-touch-icon" href="{rel('assets/apple-touch-icon.png', cur)}">
{extra_head}
</head>
<body class="{'night' if night else ''}">
<a class="skip" href="#main">{t['skip']}</a>
<header class="bar">
  <a class="mark" href="{rel(P[lang]['home'], cur)}">{MARK}<span><b>{name}</b><small>{t['formerly']}</small></span></a>
  <nav class="nav" aria-label="{t['group']}">{nav}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
  <p class="big">{name}<br><span class="it">{'ψυχογεωγραφία της πόλης' if lang == 'el' else 'psychogeography of the city'}</span></p>
  <div><nav>{''.join('<a href="%s">%s</a>' % (E(u), k) for k, u in (('Facebook', B.SOCIAL['facebook']), ('Instagram', B.SOCIAL['instagram'])))}<a href="{rel('palio/', cur)}">{'Το παλιό site (αρχείο)' if lang == 'el' else 'The old site (archive)'}</a></nav>
  <p>{E(t['formerly'])} (2020–2026) · {E(t['founder'])}: {'Ελισσάβετ Διονυσοπούλου' if lang == 'el' else 'Elissavet Dionysopoulou'}</p></div>
</div></footer>
{scripts}
</body>
</html>
'''


def write(path, content):
    fp = os.path.join(OUT, path, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf8').write(content)


def other(lang):
    return 'en' if lang == 'el' else 'el'


def ev_meta(e, lang):
    return B.ev_meta(e, lang)


def ev_title(e, lang):
    return tr(e['title'], lang)


# ------------------------------------------------------------- αρχική
def build_home(lang):
    cur = P[lang]['home']
    t = T[lang]
    pub = [e for e in EXS if not e.get('draft')]
    data_m = []
    for m in MEMBERS:
        ex = exs_of(m)
        nw = n_works(m)
        meta = []
        if nw: meta.append('%d %s' % (nw, t['work1'] if nw == 1 else t['works']))
        if ex: meta.append('%d %s' % (len(ex), t['route1'] if len(ex) == 1 else t['routes']))
        meta.append('%s %s' % (t['since'], m.get('since') or (ex[0]['year'] if ex else '')))
        fi = first_img(m)
        data_m.append({'slug': m['slug'], 'name': m[lang]['name'], 'initials': initials(m, lang), 'url': rel(apath(m, lang), cur),
                       'thumb': data_uri(fi) if fi else None, 'works': nw, 'exs': [e['slug'] for e in ex],
                       'first': min([e['year'] for e in ex if not e.get('draft')] or [m.get('since') or 2020]),
                       'founder': m.get('status') == 'founder', 'meta': ' · '.join(meta),
                       'circle': m.get('circle') or 'friends', 'teacher': m.get('status') == 'founder' or bool(m.get('teacher')),
                       'past': m.get('status') == 'past'})
    data_e = [{'slug': e['slug'], 'year': e['year'], 'title': ev_title(e, lang), 'meta': plain(ev_meta(e, lang)) or (t['draftNote'] if e.get('draft') else ''),
               'url': rel(epath(e, lang), cur), 'participants': B.PART.get(e['slug'], []), 'draft': bool(e.get('draft'))} for e in EXS]
    latest = max(range(len(EXS)), key=lambda i: (not EXS[i].get('draft'), len(B.PART.get(EXS[i]['slug'], [])) > 1, str(EXS[i].get('date') or EXS[i]['year'])))
    data = {'strings': {}, 'members': data_m, 'exhibitions': data_e, 'defaultRoute': latest}
    chip = lambda e: '<button type="button" data-route="%s" aria-pressed="false">%s</button>' % (
        e['slug'], ('<span class="draft">%s</span>' % E(ev_title(e, lang))) if e.get('draft') else E(ev_title(e, lang)))
    yrs = sorted({e['year'] for e in EXS}, reverse=True)   # οι νεότερες πρώτες: η λίστα μεγαλώνει προς τα κάτω χωρίς να κόβεται
    chips = ''.join('<div class="rt-year"><span class="y">%s</span><div>%s</div></div>' % (y, ''.join(chip(e) for e in EXS if e['year'] == y)) for y in yrs)
    arch_m = ''.join('<li><a href="%s">%s<small>%s</small></a></li>' % (rel(apath(m, lang), cur), E(m[lang]['name']), E(d['meta']))
                     for m, d in sorted(zip(MEMBERS, data_m), key=lambda md: (md[0].get('status') == 'past', abc(md[0], lang))))
    arch_e = ''.join('<li><a href="%s"><span><span class="y">%s</span> %s</span><small>%s</small></a></li>'
                     % (rel(epath(e, lang), cur), e['year'], E(ev_title(e, lang)), t['proposal'] if e.get('draft') else E(plain(tr(e.get('venue'), lang))))
                     for e in reversed(EXS))
    hb = B.PAGES['home'][lang]['blocks']
    lines = [l for l in re.findall(r'<p>(.*?)</p>', hb[5]['html'], re.S) if len(plain(l)) < 90 and ('.' in plain(l))][:3]

    def emph(l):  # η τελευταία φράση σε πλάγια serif
        s = plain(l)
        parts = s.split('. ', 1)
        return E(parts[0]) + '. <span class="it">' + E(parts[1]) + '</span>' if len(parts) == 2 else E(s)
    manifest = ''.join('<p class="line">%s</p>' % emph(l) for l in lines)
    draft = next((e for e in reversed(EXS) if e.get('draft') and e.get('series') == 'platforms'), None)
    nxt = ''
    if draft:
        title = ev_title(draft, lang).split(' — ')
        nxt = f'''<section class="next" aria-labelledby="nx">
  <div class="txt">
    <h2 id="nx">{E(title[0])}{('<span class="it">%s</span>' % E(title[1])) if len(title) > 1 else ''}</h2>
    <p class="yr">{E(tr(draft.get('subtitle'), lang) or str(draft['year']))}</p>
    <p>{E(plain(re.search(r'<p>(.*?)</p>', tr(draft.get('text'), lang), re.S).group(1)) if tr(draft.get('text'), lang) else '')}</p>
    <a class="btn" href="{rel(epath(draft, lang), cur)}">{t['see']}</a></div>
  <div class="table-art" aria-hidden="true">{TABLE_SVG}</div>
</section>'''
    body = f'''<section class="stage" aria-label="{t['city']}">
  <div id="scene"></div>
  <div class="loading" role="status">{t['loading']}&nbsp;<b>0%</b></div>
  <div class="title"><h1>Ars <span class="it">in</span> Arca</h1><p>{t['lede']}</p></div>
  <div class="views" role="group" aria-label="view"><button type="button" data-view="city" aria-pressed="true">{t['city']}</button><button type="button" data-view="archive" aria-pressed="false">{t['archive']}</button></div>
  <p class="hint">{t['hint']}</p>
  <aside class="panel" hidden aria-live="polite"><button type="button" class="p-close" aria-label="{t['close']}">×</button>
    <div class="p-fig"></div><h2 class="p-name"></h2><p class="p-meta"></p><ul class="p-routes"></ul><a class="btn p-link" href="#">{t['open']}</a></aside>
  <div class="routes"><p class="route-cap" aria-live="polite"></p>
    <div class="route-bar"><button type="button" class="rt-step" data-step="-1" aria-label="{t['prevEv']}">←</button><button type="button" class="rt-cur" aria-expanded="false" aria-controls="rt-menu" title="{t['allEv']}"><span class="y"></span><span class="rt-t"></span><span class="rt-n"></span><span class="rt-c" aria-hidden="true">▴</span></button><button type="button" class="rt-step" data-step="1" aria-label="{t['nextEv']}">→</button></div>
    <div class="route-menu" id="rt-menu" role="group" aria-label="{t['allEv']}" hidden><p class="rt-h">{t['allEv']}</p>{chips}</div></div>
  <section id="archive" class="archive" hidden tabindex="-1" aria-label="{t['archive']}"><div class="cols">
    <div><h2>{t['artists']}</h2><ul>{arch_m}</ul></div><div><h2>{t['events']}</h2><ul>{arch_e}</ul></div></div></section>
</section>
<section class="manifest"><div class="wrap">{manifest}<p><a class="btn" href="{rel(P[lang]['group'], cur)}">{t['more']}</a></p></div></section>
{nxt}'''
    # Ένα απλό (όχι module) script με ενσωματωμένο το Three.js: ανοίγει και με διπλό κλικ από τον δίσκο.
    head = ''
    osm = open(os.path.join(B.ROOT, 'data', 'map', 'osm-athina.json'), encoding='utf8').read()   # δρόμοι © OpenStreetMap contributors (ODbL)
    scripts = ('<script type="application/json" id="arca-data">%s</script>\n<script type="application/json" id="osm-data">%s</script>\n<script src="%s" defer></script>'
               % (json.dumps(data, ensure_ascii=False).replace('</', '<\\/'), osm, rel('assets/app.bundle.js', cur)))
    write(cur, page(lang, cur, 'Ars in Arca — ' + t['lede'], body, 'home', P[other(lang)]['home'], night=True, extra_head=head, scripts=scripts))


TABLE_SVG = '''<svg viewBox="0 0 600 420" preserveAspectRatio="xMidYMid meet">
<rect width="600" height="420" fill="#f7f3ec"/>
<g fill="none" stroke="#c9a24a" stroke-width="3" stroke-linecap="round">''' + ''.join(
    '<path d="M%d %d h26 M%d %d v14 M%d %d v14"/>' % (x - 70, y, x + 42, y - 7, x + 50, y - 7) for x in (110, 300, 490) for y in (110, 300)) + '''</g>''' + ''.join(
    '<circle cx="%d" cy="%d" r="54" fill="#fff" stroke="#e3ded4" stroke-width="2"/><circle cx="%d" cy="%d" r="36" fill="none" stroke="#ece8e0" stroke-width="2"/>' % (x, y, x, y) for x in (110, 300, 490) for y in (110, 300)) + ''.join(
    '<circle cx="%d" cy="%d" r="15" fill="rgba(191,201,212,.35)" stroke="#bfc9d4" stroke-width="1.5"/>' % (x + 62, y - 46) for x in (110, 300, 490) for y in (110, 300)) + '''
<text x="300" y="306" text-anchor="middle" font-family="Piazzolla, serif" font-style="italic" font-size="22" fill="#9c0d57">σκέτη!</text></svg>'''


# ------------------------------------------------------------- καλλιτέχνες
def build_artists(lang):
    cur = P[lang]['artists']
    t = T[lang]
    act = sorted([m for m in MEMBERS if m.get('status') in ('active', 'founder')], key=lambda m: abc(m, lang))
    past = sorted([m for m in MEMBERS if m.get('status') == 'past'], key=lambda m: abc(m, lang))

    def tile(m):
        ph = ('<img src="%s" alt="" loading="lazy">' % img(m['photo'], 't', cur)) if m.get('photo') else '<span class="pi">%s</span>' % E(initials(m, lang))
        nm, sn = m[lang]['name'], surname(m, lang)
        i = nm.rfind(sn)
        label = E(nm[:i]) + '<b>%s</b>' % E(sn) + E(nm[i + len(sn):])   # το επώνυμο έντονο: φαίνεται ότι η σειρά είναι κατά επώνυμο
        return '<a href="%s">%s<span>%s</span></a>' % (rel(apath(m, lang), cur), ph, label)

    def grouped(ms):   # ένα γράμμα πάνω από κάθε ομάδα επωνύμων
        out, last = [], None
        for m in ms:
            ch = abc(m, lang)[0][:1]
            if ch != last:
                out.append('<h3 class="abc-l">%s</h3>' % E(ch)); last = ch
            out.append(tile(m))
        return ''.join(out)
    body = f'''<div class="wrap"><section class="hero"><h1>{t['artists']}</h1><p class="lede">{E(t['lede'])}</p></section>
<section class="block"><div class="people">{grouped(act)}</div></section>
{('<section class="block"><h2>%s</h2><div class="people">%s</div></section>' % (t['former'], ''.join(tile(m) for m in past))) if past else ''}</div>'''
    write(cur, page(lang, cur, t['artists'] + ' — Ars in Arca', body, 'artists', P[other(lang)]['artists'], scripts='<script src="%s" defer></script>' % rel('assets/pages.js', cur)))


def build_artist(m, lang):
    cur = apath(m, lang)
    t = T[lang]
    d = m[lang]
    por = ('<img class="portrait" src="%s" alt="%s">' % (img(m['photo'], 'm', cur), E(d['name']))) if m.get('photo') else '<div class="tile-ini" aria-hidden="true">%s</div>' % E(initials(m, lang))
    ex = exs_of(m)
    routes = ''.join('<li><a href="%s"><span class="y">%s</span>%s<small>%s</small></a></li>' % (
        rel(epath(e, lang), cur), e['year'], E(ev_title(e, lang)), E(B.group_name(e['year']) + (' · ' + t['proposal'] if e.get('draft') else ''))) for e in reversed(ex))
    secs = []
    for s in sorted(works_of(m, lang), key=lambda s: s['ex'] is None):   # πρώτα οι δράσεις της ομάδας, μετά τα άλλα έργα
        if not s['items'] and not s['texts']:
            continue
        head = ''
        if s['ex']:
            head = '<div class="sec-title"><h3><a href="%s">%s</a></h3><span class="y">%s</span></div>' % (rel(epath(s['ex'], lang), cur), E(ev_title(s['ex'], lang)), s['ex']['year'])
        elif s['title']:
            head = '<div class="sec-title"><h3>%s</h3></div>' % E(s['title'].title() if s['title'].isupper() else s['title'])
        txt = ''.join('<div class="prose">%s</div>' % strip_links(x, cur) for x in s['texts'])
        figs = ''.join('<figure class="work"><button type="button" data-full="%s" data-title="%s"><img src="%s" alt="%s" loading="lazy"></button><figcaption>%s%s</figcaption></figure>' % (
            img(it['src'], 'l', cur), E(it['title']), img(it['src'], 'm', cur), E(it['title'] or d['name']),
            ('<b>%s</b>' % E(it['title'])) if it['title'] else '', cap(it['html']) + lnk(it, lang)) for it in s['items'])
        secs.append(head + txt + ('<div class="works">%s</div>' % figs if figs else ''))
    site = ('<p style="margin-top:18px"><a class="btn" href="%s" target="_blank" rel="noopener">%s →</a></p>' % (E(m['website']), t['website'])) if m.get('website') else ''
    body = f'''<div class="wrap">
<section class="hero grid2">
  <div>{por}</div>
  <div><h1>{E(d['name'])}</h1>
    <div class="meta">{''.join('<span class="chip">%s</span>' % E(x) for x in dict.fromkeys(B.group_name(e['year']) for e in ex))}<span class="num">{t['since']} {m.get('since') or ''}</span></div>
    {('<p class="quote" style="margin-top:28px">«%s»</p>' % E(d['quote'].strip('"«»“” '))) if d.get('quote') else ''}
    <div class="prose" style="margin-top:20px">{strip_links(d.get('bio'), cur) or ''}</div>
    {social(m.get('links'))}{site}
  </div>
</section>
{('<section class="block"><h2>%s</h2><ul class="routes-list">%s</ul></section>' % (t['participations'], routes)) if routes else ''}
<section class="block"><h2>{t['works'].capitalize()}</h2>{''.join(secs) or '<p class="lede">%s</p>' % t['noWorks']}</section>
</div>
<dialog class="lb" aria-label="{t['works']}"><button type="button" class="x" aria-label="{t['close']}">×</button><button type="button" class="pv" aria-label="‹">←</button><button type="button" class="nx" aria-label="›">→</button><figure><img alt=""><figcaption></figcaption></figure></dialog>'''
    write(cur, page(lang, cur, d['name'] + ' — Ars in Arca', body, 'artists', apath(m, other(lang)),
                    scripts='<script src="%s" defer></script>' % rel('assets/pages.js', cur)))


# ------------------------------------------------------------- δράσεις
def build_events(lang):
    cur = P[lang]['events']
    t = T[lang]
    rows = ''.join('<li><a href="%s"><span class="y">%s</span><span class="t">%s%s</span><small>%s<br>%s</small></a></li>' % (
        rel(epath(e, lang), cur), e['year'], E(ev_title(e, lang)), (' <span class="it">— %s</span>' % t['proposal']) if e.get('draft') else '',
        E(B.group_name(e['year'])), E(plain(tr(e.get('venue'), lang)))) for e in reversed(EXS))
    body = f'''<div class="wrap"><section class="hero"><h1>{t['events']}</h1><p class="lede">{E(t['lede'])}</p></section>
<section class="block"><ul class="ev-list">{rows}</ul></section></div>'''
    write(cur, page(lang, cur, t['events'] + ' — Ars in Arca', body, 'events', P[other(lang)]['events'], scripts='<script src="%s" defer></script>' % rel('assets/pages.js', cur)))


def build_event(e, lang):
    cur = epath(e, lang)
    t = T[lang]
    people, works = [], []
    for slug in B.PART.get(e['slug'], []):
        m = B.MBY.get(slug)
        if not m:
            continue
        ph = ('<img src="%s" alt="" loading="lazy">' % img(m['photo'], 't', cur)) if m.get('photo') else '<span class="pi">%s</span>' % E(initials(m, lang))
        people.append('<a href="%s">%s<span>%s</span></a>' % (rel(apath(m, lang), cur), ph, E(m[lang]['name'])))
        for s in works_of(m, lang):
            if s['ex'] is e and s['items']:
                figs = ''.join('<figure class="work"><button type="button" data-full="%s" data-title="%s"><img src="%s" alt="%s" loading="lazy"></button><figcaption>%s%s</figcaption></figure>' % (
                    img(it['src'], 'l', cur), E(it['title']), img(it['src'], 'm', cur), E(it['title'] or m[lang]['name']),
                    ('<b>%s</b>' % E(it['title'])) if it['title'] else '', cap(it['html']) + lnk(it, lang)) for it in s['items'])
                works.append('<div class="sec-title"><h3><a href="%s">%s</a></h3></div><div class="works">%s</div>' % (rel(apath(m, lang), cur), E(m[lang]['name']), figs))
    gal = ''.join('<figure class="work"><button type="button" data-full="%s" data-title="%s"><img src="%s" alt="%s" loading="lazy"></button><figcaption>%s</figcaption></figure>' % (
        img(g['src'], 'l', cur), E(plain(g.get('caption') or '')), img(g['src'], 'm', cur), E(plain(g.get('caption') or ev_title(e, lang))), E(plain(g.get('caption') or '')))
        for g in e.get('gallery') or [])
    sub = tr(e.get('subtitle'), lang)
    poster = ('<img class="poster" src="%s" alt="">' % img(e['image'], 'l', cur)) if e.get('image') else ''
    body = f'''<div class="wrap">
<section class="hero">{('<p class="notice">%s</p>' % t['draftNote']) if e.get('draft') else ''}
  <h1>{E(ev_title(e, lang))}</h1>{('<p class="lede">%s</p>' % E(sub)) if sub else ''}
  <div class="meta"><span class="chip">{E(B.group_name(e['year']))}</span>{''.join('<span class="chip">%s</span>' % E(B.GROUPS[g][lang]) for g in e.get('groups') or [] if g == 'xaraktiki')}<span>{ev_meta(e, lang)}</span></div>
</section>
{poster}
{('<section class="block"><div class="prose">%s</div></section>' % strip_links(tr(e.get('text'), lang), cur)) if tr(e.get('text'), lang) else ''}
{('<section class="block"><h2>%s</h2><div class="people">%s</div></section>' % (t['participants'], ''.join(people))) if people else ''}
{('<section class="block"><h2>%s</h2>%s</section>' % (t['works'].capitalize(), ''.join(works))) if works else ''}
{('<section class="block"><h2>%s</h2><div class="works">%s</div></section>' % (t['fromShow'], gal)) if gal else ''}
</div>
<dialog class="lb" aria-label="{t['works']}"><button type="button" class="x" aria-label="{t['close']}">×</button><button type="button" class="pv" aria-label="‹">←</button><button type="button" class="nx" aria-label="›">→</button><figure><img alt=""><figcaption></figcaption></figure></dialog>'''
    write(cur, page(lang, cur, ev_title(e, lang) + ' — Ars in Arca', body, 'events', epath(e, other(lang)),
                    scripts='<script src="%s" defer></script>' % rel('assets/pages.js', cur)))


# ------------------------------------------------------------- η ομάδα
def build_group(lang):
    cur = P[lang]['group']
    t = T[lang]
    hb, ab, fb = (B.PAGES[k][lang]['blocks'] for k in ('home', 'about', 'founder'))
    vid = next((b for b in ab if b['t'] == 'video'), None)
    fm = next((m for m in MEMBERS if m.get('status') == 'founder'), None)
    gal = next((b for b in fb if b['t'] == 'gallery'), None)
    fworks = ''.join('<figure class="work"><button type="button" data-full="%s"><img src="%s" alt="" loading="lazy"></button><figcaption></figcaption></figure>' % (
        img(it['src'], 'l', cur), img(it['src'], 'm', cur)) for it in (gal['items'] if gal else []))
    if fm:   # έργα της ιδρύτριας από τις δράσεις (data/members/elissavet-dionysopoulou.yaml)
        fworks = ''.join('<figure class="work"><button type="button" data-full="%s" data-title="%s"><img src="%s" alt="%s" loading="lazy"></button><figcaption><b>%s</b>%s</figcaption></figure>' % (
            img(it['src'], 'l', cur), E(it['title']), img(it['src'], 'm', cur), E(it['title']), E(it['title']),
            E(' · %s %s' % (s['ex']['year'], ev_title(s['ex'], lang)) if s['ex'] else '')) for s in works_of(fm, lang) for it in s['items']) + fworks
    rich = [b for b in fb if b['t'] == 'rich']
    names = ''.join('<li><a><span class="y">%s–%s</span>%s</a></li>' % (n['from'], n.get('until') or '', E(n['name'])) for n in B.NAMES)
    lede = ' '.join(re.split(r'(?<=[.!;])\s+', plain(hb[11]['html']))[:2])   # οι δύο πρώτες προτάσεις
    body = f'''<div class="wrap">
<section class="hero"><h1>{t['group']}</h1><p class="lede">{E(lede)}</p></section>
<section class="block grid2"><div><h2>{E(hb[4]['text'])}</h2></div><div class="prose">{strip_links(hb[5]['html'], cur)}</div></section>
<section class="block grid2"><div><h2>{E(ab[2]['text'])}</h2></div><div class="prose">{strip_links(ab[3]['html'], cur)}</div></section>
{('<section class="block video"><h2>%s</h2><video controls preload="metadata" playsinline src="%s"></video></section>' % (t['video'], rel(copy_raw(vid['src']), cur))) if vid else ''}
<section class="block grid2" id="founder"><div><img class="portrait" src="{img(fb[1]['src'], 'm', cur)}" alt="{E(fb[2]['text'])}"></div>
  <div><h2 style="font-size:clamp(36px,4.6vw,64px)">{E(fm[lang]['name'] if fm else fb[2]['text'])}</h2><p class="meta"><span class="chip">{t['founder']}</span></p>
  <div class="prose" style="margin-top:24px">{''.join(strip_links(b['html'], cur) for b in rich)}</div>{social(fm.get('links') if fm else [])}</div></section>
{('<section class="block"><h2>%s</h2><div class="works">%s</div></section>' % (t['works'].capitalize(), fworks)) if fworks else ''}
<section class="block"><h2>{t['names']}</h2><ul class="routes-list">{names}</ul></section>
</div>
<dialog class="lb" aria-label="{t['works']}"><button type="button" class="x" aria-label="{t['close']}">×</button><button type="button" class="pv" aria-label="‹">←</button><button type="button" class="nx" aria-label="›">→</button><figure><img alt=""><figcaption></figcaption></figure></dialog>'''
    write(cur, page(lang, cur, t['group'] + ' — Ars in Arca', body, 'group', P[other(lang)]['group'],
                    scripts='<script src="%s" defer></script>' % rel('assets/pages.js', cur)))


raw = {}


def copy_raw(src):
    name = 'media/%s%s' % (hashlib.sha1(src.encode()).hexdigest()[:12], os.path.splitext(src)[1].lower())
    raw[src] = name
    return name


# ------------------------------------------------------------- ανακατευθύνσεις από το v1
def redirects():
    stub = lambda to: '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=%s"><link rel="canonical" href="%s"><a href="%s">→</a>' % (to, to, to)
    pairs = [('σχετικά-με-εμάς/', 'group/'), ('διονυσοπούλου-ελισσάβετ/', 'group/#founder'), ('μέλη/', 'artists/'), ('δράσεις/', 'events/'),
             ('en/home-en/', 'en/'), ('en/about/', 'en/group/'), ('en/elizabeth-dionyssopoulou/', 'en/group/#founder'), ('en/team-members/', 'en/artists/')]
    for m in MEMBERS:
        if m.get('status') == 'founder':
            continue
        for lang in LANGS:
            pairs.append((B.member_path(m, lang), apath(m, lang)))
    for e in B.EXS:
        for lang in LANGS:
            pairs.append((B.ev_path(e, lang), epath(e, lang)))
    for old, new in pairs:
        write(old, stub(rel(new, old)))


NOT_FOUND = """<!doctype html><html lang="el"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Δεν βρέθηκε – Ars in Arca</title>
<script>(function(){var d=decodeURI(location.pathname),q=location.search+location.hash,n=null;
if(/^\/v2(\/|$)/.test(d))n=d.replace(/^\/v2/,'')||'/';
else if(/^\/site-v2(\/|$)/.test(d))n=d.replace(/^\/site-v2/,'')||'/';
else if(/^\/docs(\/|$)/.test(d))n=d.replace(/^\/docs/,'/palio');
if(n&&n!==d)location.replace(encodeURI(n)+q);})();</script>
<style>body{font-family:system-ui,sans-serif;background:#120b10;color:#efe4d6;text-align:center;padding:14vh 1.5rem}a{color:#ff2e93}</style>
<h1>Η σελίδα δεν βρέθηκε</h1><p>Page not found.</p><p><a href="/">Ars in Arca</a> · <a href="/palio/">Το παλιό site</a></p></html>
"""


def main():
    if os.path.exists(OUT):
        for r, ds, fs in os.walk(OUT):
            if os.sep + 'media' in r + os.sep:
                continue
            for f in fs:
                if f.endswith(('.html', '.js', '.css', '.json')):
                    os.remove(os.path.join(r, f))
    for lang in LANGS:
        build_home(lang); build_group(lang); build_artists(lang); build_events(lang)
        for m in MEMBERS:
            if m.get('status') != 'founder':
                build_artist(m, lang)
        for e in EXS:
            build_event(e, lang)
    redirects()
    os.makedirs(os.path.join(OUT, 'assets', 'vendor', 'addons', 'controls'), exist_ok=True)
    for f in ('style.css', 'app.bundle.js', 'pages.js'):
        shutil.copy2(os.path.join(SRC2, f), os.path.join(OUT, 'assets', f))
    for f in ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'icon-512.png'):
        shutil.copy2(os.path.join(SRC2, 'icons', f), os.path.join(OUT, 'assets', f))
    shutil.copy2(os.path.join(SRC2, 'icons', 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    shutil.copy2(os.path.join(SRC2, 'vendor', 'three.module.min.js'), os.path.join(OUT, 'assets', 'vendor', 'three.module.min.js'))
    shutil.copy2(os.path.join(SRC2, 'vendor', 'OrbitControls.js'), os.path.join(OUT, 'assets', 'vendor', 'addons', 'controls', 'OrbitControls.js'))
    for src, name in raw.items():
        d = os.path.join(OUT, name)
        if not os.path.exists(d):
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(os.path.join(B.SRC_UP, src), d)
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    # 404: παλιές διευθύνσεις → σωστή θέση (το v2 ήταν στο /v2/, το αντίγραφο του παλιού site είναι πλέον στο /palio/)
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf8').write(NOT_FOUND)
    write_media()
    print('v2 σελίδες:', len([1 for r, _, fs in os.walk(OUT) for f in fs if f == 'index.html']))


if __name__ == '__main__':
    main()
