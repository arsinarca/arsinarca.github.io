"""Μετατρέπει τις σελίδες WordPress/Elementor του arsinarca.com (από _export/html)
σε δομημένα δεδομένα: data/site.json.  Τρέχει μία φορά· μετά τα δεδομένα
διορθώνονται απευθείας στο data/site.json."""
import json, re, glob, os, urllib.parse
from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, '_export')
UP = '/wp-content/uploads/'
KEEP = {'p', 'br', 'strong', 'b', 'em', 'i', 'a', 'ul', 'ol', 'li'}


def local(url):
    """wp-content URL -> τοπική διαδρομή μέσα στο uploads/ (αρχικό μέγεθος)."""
    if not url or UP not in url:
        return None
    p = urllib.parse.unquote(url.split(UP, 1)[1])
    p = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', p)
    return p if os.path.exists(os.path.join(EXP, 'uploads', p)) else None


def clean_html(node):
    node = BeautifulSoup(str(node), 'lxml')
    body = node.body or node
    # γραμμές που το WordPress χωρίζει με <div>/<h*>: κράτα την αλλαγή γραμμής
    for t in body.find_all(['div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        if t.get_text(strip=True):
            t.insert_after(node.new_tag('br'))
    for t in body.find_all(True):
        if t.name not in KEEP:
            t.unwrap()
        else:
            href = t.get('href')
            t.attrs = {}
            if t.name == 'a' and href:
                t['href'] = href
    h = ''.join(str(c) for c in body.contents)
    h = h.replace('\xa0', ' ')
    h = re.sub(r'<br/?>', '<br>', h)
    h = re.sub(r'(\s*<br>\s*){2,}', '</p><p>', h)          # διπλή αλλαγή = νέα παράγραφος
    h = re.sub(r'(<p>)\s*<br>|<br>\s*(</p>)', r'\1\2', h)    # όχι <br> στην αρχή/τέλος παραγράφου
    h = re.sub(r'<br>\s*(<p>|<ul>|<ol>)', r'\1', h)
    h = re.sub(r'(</p>|</ul>|</ol>)\s*<br>', r'\1', h)
    h = re.sub(r'<br>\s*$', '', h.strip())
    return normalize(h)


INLINE = {'a', 'strong', 'b', 'em', 'i', 'br'}


def normalize(h):
    """Σωστές παράγραφοι: κείμενο έξω από <p> τυλίγεται, άδειες <p> φεύγουν."""
    body = BeautifulSoup('<div>' + h + '</div>', 'lxml').div
    out, run = [], []

    def flush():
        txt = ''.join(str(x) for x in run).strip()
        txt = re.sub(r'^(<br/?>\s*)+|(\s*<br/?>)+$', '', txt)
        if BeautifulSoup(txt, 'lxml').get_text(strip=True):
            out.append('<p>' + txt + '</p>')
        run.clear()

    for c in list(body.contents):
        if isinstance(c, NavigableString) or c.name in INLINE:
            run.append(c)
        else:
            flush()
            if c.name == 'p':
                inner = re.sub(r'^(<br/?>\s*)+|(\s*<br/?>)+$', '', c.decode_contents().strip())
                if BeautifulSoup(inner, 'lxml').get_text(strip=True):
                    out.append('<p>' + inner + '</p>')
            elif c.get_text(strip=True):
                out.append(str(c))
    flush()
    h = '\n'.join(out).replace('<br/>', '<br>')
    return re.sub(r'[ \t]+\n', '\n', h).strip()


def text(node):
    return re.sub(r'\s+', ' ', node.get_text(' ')).strip()


def blocks_of(path):
    s = BeautifulSoup(open(path, encoding='utf8').read(), 'lxml')
    title = s.title.get_text().split('–')[0].strip() if s.title else ''
    root = s.select_one('[data-elementor-type="wp-page"],[data-elementor-type="wp-post"]')
    out = []
    for w in root.select('.elementor-widget'):
        if w.find_parent(class_='elementor-widget'):
            continue
        typ = (w.get('data-widget_type') or '').split('.')[0]
        if typ == 'heading':
            h = w.find(re.compile('^h[1-6]$')) or w
            t = text(h)
            if t:
                lvl = int(h.name[1]) if h.name and h.name[0] == 'h' else 2
                a = h.find('a')
                out.append({'t': 'h', 'level': lvl, 'text': t, **({'href': a['href']} if a and a.get('href') else {})})
        elif typ == 'text-editor':
            c = w.select_one('.elementor-widget-container') or w
            h = clean_html(c)
            if text(c):
                out.append({'t': 'rich', 'html': h})
        elif typ == 'image':
            img = w.find('img')
            src = local(img.get('data-src') or img.get('src')) if img else None
            a = w.find('a')
            if src and not src.endswith('quotes.svg'):
                out.append({'t': 'img', 'src': src, **({'href': a['href']} if a and a.get('href') else {})})
        elif typ == 'video':
            st = json.loads(w.get('data-settings') or '{}')
            v = st.get('hosted_url', {}).get('url') if isinstance(st.get('hosted_url'), dict) else None
            v = v or (w.find('video') or {}).get('src')
            if v and local(v):
                out.append({'t': 'video', 'src': local(v)})
        elif typ == 'button':
            a = w.find('a')
            if a:
                out.append({'t': 'button', 'text': text(a), 'href': a.get('href')})
        elif typ in ('social-icons', 'icon'):
            links = [a['href'] for a in w.find_all('a', href=True)]
            if links:
                out.append({'t': 'links', 'hrefs': links})
        elif typ == 'wp-widget-metaslider_widget':
            items = []
            for li in w.select('li.ms-image, ul.slides > li'):
                img = li.find('img')
                src = local(img.get('data-src') or img.get('src')) if img else None
                cap = li.select_one('.caption')
                if src:
                    items.append({'src': src, 'caption': clean_html(cap) if cap and text(cap) else ''})
            if items:
                out.append({'t': 'gallery', 'items': items})
        elif typ in ('divider', 'icon-box'):
            continue
    return title, out


def group_works(blocks):
    """[img, h, rich?] -> work."""
    res, i = [], 0
    while i < len(blocks):
        b = blocks[i]
        nx = blocks[i + 1] if i + 1 < len(blocks) else None
        if b['t'] == 'img' and nx and nx['t'] == 'h' and nx['level'] >= 2:
            w = {'t': 'work', 'src': b['src'], 'title': nx['text'], 'html': ''}
            j = i + 2
            if j < len(blocks) and blocks[j]['t'] == 'rich':
                w['html'] = blocks[j]['html']
                j += 1
            res.append(w)
            i = j
        else:
            res.append(b)
            i += 1
    return res


def split_members(blocks):
    """Σελίδα μελών: κάθε μέλος ξεκινά με [img, h]."""
    members, cur = [], None
    for i, b in enumerate(blocks):
        nx = blocks[i + 1] if i + 1 < len(blocks) else None
        if b['t'] == 'h' and b['text'].startswith('Why Love Nature'):
            break
        if b['t'] == 'img' and nx and nx['t'] == 'h':
            cur = {'photo': b['src'], 'blocks': []}
            members.append(cur)
            continue
        if cur is not None:
            cur['blocks'].append(b)
    out = []
    for m in members:
        bl = m['blocks']
        name = bl[0]['text']
        quote = bl[1]['text'].strip('"“”«»') if len(bl) > 1 and bl[1]['t'] == 'h' else ''
        bio = ''.join(b['html'] for b in bl if b['t'] == 'rich')
        hrefs, more = [], None
        for b in bl:
            if b['t'] == 'button':
                more = b['href']
            if b['t'] == 'links':
                hrefs += b['hrefs']
        for a in BeautifulSoup(bio, 'lxml').find_all('a', href=True):
            hrefs.append(a['href'])
        # τα links του βιογραφικού στο τέλος βγαίνουν ως ξεχωριστά κουμπιά
        bio = re.sub(r'<p>\s*<a [^>]*>[^<]*</a>\s*</p>', '', bio)
        photo = m['photo'] if 'service-3' not in m['photo'] else None
        out.append({'name': name, 'quote': quote, 'photo': photo, 'bio': bio,
                    'links': list(dict.fromkeys(hrefs)), 'more': more})
    return out


H = lambda f: os.path.join(EXP, 'html', f + '.html')

# --- μέλη: αντιστοίχιση ελληνικής/αγγλικής σελίδας και slug ---
MEMBERS = [  # slug, gr page, en page
    ('mairi-kotzampougiouk', 'μέλη__μαίρη-κοτζαμπουγιούκ', 'en__team-members__mairi-kotzampougiouk'),
    ('archontoula-athanasiou', 'μέλη__athanasiou-arxontoula', 'en__team-members__athanasiou-arxontoula-en'),
    ('elina-kechagiadaki', None, None),
    ('eleni-mavronikola', 'μέλη__ελένη-μαυρονικόλα', 'en__team-members__eleni-mavronikola'),
    ('maria-aretaki', 'μέλη__μαρία-αρετάκη', 'en__team-members__maria-aretaki'),
    ('anastasis-argyropoulos', 'μέλη__αναστάσης-αργυρόπουλος', 'en__team-members__anastasis-argyropoulos'),
    ('maria-papakonstantinou', 'μέλη__μαρία-παπακωνσταντίνου', 'en__team-members__maria-papakonstantinou'),
    ('athanasios-beroutsos', None, None),
    ('konstantinos-panagiotopoulos-michalas', 'μέλη__κωνσταντίνος-παναγιωτόπουλος-μιχαλά', 'en__team-members__konstantinos-panagiotopoulos-michalas'),
    ('nikos-lampropoulos', None, None),
    ('ioanna-douma', 'μέλη__ιωάννα-δούμα', 'en__team-members__ioanna-douma'),
    ('aundrea-bell', 'μέλη__aundrea-bell-el', 'en__team-members__aundrea-bell-en'),
    ('konstantina-georgala-grigoriou', None, None),
    ('foteini-efstathiou', None, None),
    ('ioanna-karantzi', None, None),
    ('despoina-syregkou', 'μέλη__δέσποινα-συρεγκού', 'en__team-members__despoina-syregkou'),
    ('efi-terzi', 'μέλη__έφη-τερζή', 'en__team-members__efi-terzi'),
]


def member_page(f):
    _, bl = blocks_of(H(f))
    # ο τίτλος-κεφαλίδα «… - Έργα, Εκθέσεις & Συμμετοχές» φυλάγεται χωριστά
    tit = [b['text'] for b in bl if b['t'] == 'h' and ' - ' in b['text'] and b['level'] <= 3]
    member_page.title = tit[0] if tit else ''
    bl = [b for b in bl if not (b['t'] == 'h' and ' - ' in b['text'] and b['level'] <= 3)]
    # σύντομα μονογραμμικά κείμενα = ετικέτες ενότητας (π.χ. «CheapArt – 2023»)
    for b in bl:
        if b['t'] == 'rich':
            plain = BeautifulSoup(b['html'], 'lxml').get_text('\n').strip()
            lines = [l.strip() for l in plain.split('\n') if l.strip()]
            if 0 < len(lines) <= 2 and len(plain) < 90 and ':' not in plain:
                b.clear(); b.update({'t': 'label', 'lines': lines})
    return group_works(bl)


site = {'pages': {}, 'members': []}
for lang, home, about, soul, team in [
        ('el', 'index', 'σχετικά-με-εμάς', 'διονυσοπούλου-ελισσάβετ', 'μέλη'),
        ('en', 'en__home-en', 'en__about', 'en__elizabeth-dionyssopoulou', 'en__team-members')]:
    for key, f in [('home', home), ('about', about), ('founder', soul)]:
        t, bl = blocks_of(H(f))
        site['pages'].setdefault(key, {})[lang] = {'title': t, 'blocks': bl}
    _, tb = blocks_of(H(team))
    lst = split_members(tb)
    assert len(lst) == len(MEMBERS), (lang, len(lst), [m['name'] for m in lst])
    for i, m in enumerate(lst):
        slug, gr, en = MEMBERS[i]
        if len(site['members']) <= i:
            site['members'].append({'slug': slug, 'photo': m['photo'], 'links': m['links'], 'el': {}, 'en': {}})
        rec = site['members'][i]
        rec[lang] = {'name': m['name'], 'quote': m['quote'], 'bio': m['bio']}
        page = gr if lang == 'el' else en
        rec['hasPage'] = bool(page)
        if page:
            rec[lang]['blocks'] = member_page(page)
            rec[lang]['pageTitle'] = member_page.title
            rec[lang]['path'] = page.replace('__', '/') + '/'

pass
json.dump(site, open(os.path.join(ROOT, '_export', 'site.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for m in site['members']:
    print(m['slug'], '|', m['el']['name'], '|', m['en']['name'], '|', len(m['el'].get('blocks', [])), len(m['en'].get('blocks', [])), '| links', len(m['links']), '| photo', bool(m['photo']))
