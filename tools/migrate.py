"""Μία φορά: μετατρέπει το data/site.json στη νέα δομή
   data/pages.yaml, data/members/<slug>.yaml, data/exhibitions/<slug>.yaml
Οι ενότητες των σελίδων μελών που αντιστοιχούν σε έκθεση συνδέονται με αυτή."""
import json, os, re, yaml
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
site = json.load(open(os.path.join(ROOT, '_export', 'site.json'), encoding='utf8'))


class Dumper(yaml.SafeDumper):
    pass


def _str(d, s):
    if '\n' in s or len(s) > 100:
        return d.represent_scalar('tag:yaml.org,2002:str', s, style='|')
    return d.represent_scalar('tag:yaml.org,2002:str', s)


Dumper.add_representer(str, _str)


def dump(obj, path, header=''):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f:
        if header:
            f.write(header)
        yaml.dump(obj, f, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=100000)


# html με μία πρόταση ανά γραμμή, για να διαβάζεται
def tidy(h):
    return re.sub(r'(</p>|<br/?>)\s*', r'\1\n', h).strip()


def tidy_blocks(bl):
    for b in bl:
        if 'html' in b:
            b['html'] = tidy(b['html'])
        for it in b.get('items', []):
            if it.get('caption'):
                it['caption'] = tidy(it['caption'])
    return bl


# ------------------------------------------------------------ εκθέσεις
EX = [
    {'slug': '2020-to-profil-tou-egkleismou', 'year': 2020, 'date': '2020-08', 'dates': {'el': 'Αύγουστος 2020', 'en': 'August 2020'},
     'title': {'el': 'Το προφίλ του Εγκλεισμού', 'en': 'The Profile of Confinement'},
     'venue': {'el': 'Αίθουσα τέχνης «Ηώς», Αθήνα', 'en': '“Eos” art gallery, Athens'},
     'groups': ['artinabox'], 'image': '2026/09/Ηώς-2020.jpg',
     'text': {'el': '<p>Η πρώτη έκθεση της ομάδας. Τα έργα δημιουργήθηκαν μέσα από το πρίσμα της Arte Povera ή Τέχνης της Ανακύκλωσης: κάθε συμμετέχων χρησιμοποίησε καθημερινά υλικά που μπορούσε να βρει στο σπίτι του και τους έδωσε μια νέα εικαστική δυνατότητα.</p>',
              'en': '<p>The group’s first exhibition. The works were created in the spirit of Arte Povera, the art of recycling: each participant used everyday materials found at home and gave them a new artistic potential.</p>'},
     'participants': ['mairi-kotzampougiouk', 'maria-aretaki'],
     'match': r'2020.*(ΕΟΣ|ΕΟS|EOS)'},
    {'slug': '2021-art-in-a-box', 'year': 2021, 'draft': True, 'dates': {'el': '2021', 'en': '2021'},
     'title': {'el': 'Art in a Box 2021', 'en': 'Art in a Box 2021'}, 'venue': {'el': '', 'en': ''},
     'groups': ['artinabox'], 'participants': ['maria-aretaki'], 'text': {'el': '', 'en': ''}},
    {'slug': '2022-art-in-a-box-eos', 'year': 2022, 'date': '2022-11', 'dates': {'el': 'Νοέμβριος 2022', 'en': 'November 2022'},
     'title': {'el': 'Art in a Box', 'en': 'Art in a Box'},
     'venue': {'el': 'Γκαλερί ΕΟΣ, Αθήνα', 'en': 'EOS gallery, Athens'},
     'groups': ['artinabox'], 'participants': ['archontoula-athanasiou', 'maria-aretaki'], 'text': {'el': '', 'en': ''},
     'match': r'2022.*(ΕΟΣ|ΕΟS|EOS)'},
    {'slug': '2022-vouli-1922-epiviosi-ensomatosi', 'year': 2022, 'date': '2022-10', 'dates': {'el': '2022 – 2023', 'en': '2022 – 2023'},
     'title': {'el': '1922: Επιβίωση – Ενσωμάτωση', 'en': '1922: Survival – Integration'},
     'subtitle': {'el': 'Ιστορίες Επιβίωσης: Μικρασιάτες πρόσφυγες και εργασία στις νέες πατρίδες', 'en': 'Stories of Survival: Asia Minor refugees and work in their new homelands'},
     'venue': {'el': 'Βιβλιοθήκη της Βουλής των Ελλήνων, Αθήνα', 'en': 'Library of the Hellenic Parliament, Athens'},
     'groups': ['artinabox'], 'participants': ['mairi-kotzampougiouk', 'eleni-mavronikola', 'maria-aretaki'], 'text': {'el': '', 'en': ''},
     'match': r'ΒΟΥΛΗ|PARLIAMENT'},
    {'slug': '2023-cheap-art', 'year': 2023, 'date': '2023-12', 'dates': {'el': 'Δεκέμβριος 2023', 'en': 'December 2023'},
     'title': {'el': 'Cheap Art 2023', 'en': 'Cheap Art 2023'}, 'venue': {'el': 'Αθήνα', 'en': 'Athens'},
     'groups': ['artinabox', 'xaraktiki'], 'participants': ['mairi-kotzampougiouk', 'maria-papakonstantinou', 'ioanna-douma', 'maria-aretaki'],
     'text': {'el': '', 'en': ''}, 'match': r'CheapArt.*2023'},
    {'slug': '2024-cheap-art', 'year': 2024, 'date': '2024-12', 'dates': {'el': 'Δεκέμβριος 2024', 'en': 'December 2024'},
     'title': {'el': 'Cheap Art 2024', 'en': 'Cheap Art 2024'}, 'venue': {'el': 'Αθήνα', 'en': 'Athens'},
     'groups': ['artinabox', 'xaraktiki'], 'participants': ['mairi-kotzampougiouk', 'maria-papakonstantinou', 'ioanna-douma', 'maria-aretaki'],
     'text': {'el': '', 'en': ''}, 'match': r'CheapArt.*2024'},
    {'slug': '2024-minas-marathoniou-dromou', 'year': 2024, 'date': '2024-10', 'dates': {'el': 'Οκτώβριος 2024', 'en': 'October 2024'},
     'title': {'el': 'Μήνας Μαραθωνίου Δρόμου', 'en': 'Marathon Road Month'},
     'subtitle': {'el': 'Marathon Art Festival — έργα στις βιτρίνες καταστημάτων', 'en': 'Marathon Art Festival — works in shop windows'},
     'venue': {'el': 'Νέα Μάκρη', 'en': 'Nea Makri'},
     'groups': ['artinabox'], 'participants': ['mairi-kotzampougiouk', 'ioanna-douma', 'eleni-mavronikola', 'maria-aretaki'],
     'text': {'el': '', 'en': ''}, 'match': r'ΜΑΡΑΘΩΝ|MARATHON'},
    {'slug': '2026-platforms-project-xartografiseis', 'year': 2026, 'date': '2026-09-17', 'dates': {'el': '17 – 20 Σεπτεμβρίου 2026', 'en': '17 – 20 September 2026'},
     'series': 'platforms',
     'title': {'el': 'Χαρτογραφήσεις', 'en': 'Mappings'},
     'subtitle': {'el': 'Platforms Project 2026', 'en': 'Platforms Project 2026'},
     'venue': {'el': 'Καπνεργοστάσιο της Βουλής των Ελλήνων, Αθήνα', 'en': 'Tobacco Factory – Hellenic Parliament, Athens'},
     'curator': {'el': 'Ελισσάβετ Διονυσοπούλου', 'en': 'Elissavet Dionysopoulou'},
     'groups': ['artinabox'], 'image': '2026/09/FB-cover-2026-teliko-τελικο-scaled.png',
     'facebook': 'https://www.facebook.com/events/2137883056799916/',
     'participants': ['eleni-mavronikola', 'aundrea-bell', 'efi-terzi'],
     'text': {'el': '', 'en': ''}},
]
# κείμενο Platforms από την αρχική σελίδα
for L in ('el', 'en'):
    EX[-1]['text'][L] = tidy(site['pages']['home'][L]['blocks'][16]['html'])

# ------------------------------------------------------------ μέλη
SECTION_WORDS = re.compile(r'^(ΑΛΛΑ ΕΡΓΑ|ΕΡΓΑ|PROJECTS|ΠΑΙΧΝΙΔΟΤΟΠΟΣ|PLAYGROUND)', re.I)


def ex_for(text):
    for e in EX:
        if e.get('match') and re.search(e['match'], text, re.I):
            return e['slug']
    return None


def split_sections(blocks):
    secs = [{'title': None, 'exhibition': None, 'blocks': []}]
    for b in blocks:
        txt = None
        if b['t'] == 'label':
            txt = ' — '.join(b['lines'])
        elif b['t'] == 'rich':
            plain = BeautifulSoup(b['html'], 'lxml').get_text(' ').strip()
            if re.search(r'ΒΟΥΛΗΣ? ΤΩΝ ΕΛΛΗΝΩΝ|HELLENIC PARLIAMENT', plain) and len(plain) < 120:
                txt = re.sub(r'\s+', ' ', BeautifulSoup(b['html'].replace('</p>', ' — </p>'), 'lxml').get_text(' ')).strip(' —')
        if txt is not None:
            ex = ex_for(txt)
            if ex or SECTION_WORDS.search(txt):
                secs.append({'title': txt, 'exhibition': ex, 'blocks': []})
                continue
            if b['t'] == 'label':  # λεζάντα, όχι ενότητα
                b = {'t': 'rich', 'html': '<p>' + '<br>'.join(b['lines']) + '</p>'}
        secs[-1]['blocks'].append(b)
    if not secs[0]['blocks'] and len(secs) > 1:
        secs.pop(0)
    return secs


os.makedirs(os.path.join(D, 'members'), exist_ok=True)
order = 0
for m in site['members']:
    order += 1
    rec = {'slug': m['slug'], 'order': order * 10, 'status': 'active', 'since': 2020, 'until': None,
           'photo': m['photo'], 'links': m['links'],
           'website': {'elina-kechagiadaki': 'https://ekehayedaki.com/', 'athanasios-beroutsos': 'https://www.beroutsos.gr/',
                       'nikos-lampropoulos': 'https://www.nikosmine.com/', 'aundrea-bell': 'https://www.aundreabell.com/'}.get(m['slug']),
           'page': {L: m[L]['path'] for L in ('el', 'en') if m.get('hasPage')} or None,
           'el': {'name': m['el']['name'], 'quote': m['el']['quote'], 'bio': tidy(m['el']['bio']), 'pageTitle': m['el'].get('pageTitle', '')},
           'en': {'name': m['en']['name'], 'quote': m['en']['quote'], 'bio': tidy(m['en']['bio']), 'pageTitle': m['en'].get('pageTitle', '')},
           'sections': []}
    if m.get('hasPage'):
        se, sn = split_sections(m['el']['blocks']), split_sections(m['en']['blocks'])
        if len(se) != len(sn):
            print('!! διαφορετικός αριθμός ενοτήτων', m['slug'], len(se), len(sn))
        for i in range(max(len(se), len(sn))):
            a = se[i] if i < len(se) else {'title': None, 'exhibition': None, 'blocks': []}
            b = sn[i] if i < len(sn) else {'title': None, 'exhibition': None, 'blocks': []}
            sec = {}
            if a['exhibition'] or b['exhibition']:
                sec['exhibition'] = a['exhibition'] or b['exhibition']
            if a['title'] or b['title']:
                sec['title'] = {'el': a['title'] or '', 'en': b['title'] or ''}
            sec['el'] = tidy_blocks(a['blocks'])
            sec['en'] = tidy_blocks(b['blocks'])
            rec['sections'].append(sec)
    dump(rec, os.path.join(D, 'members', m['slug'] + '.yaml'),
         '# Μέλος της ομάδας. status: active | past · since/until: χρονιές · photo: διαδρομή στο uploads ή κενό\n')
    print(m['slug'], [s.get('exhibition') or (s.get('title') or {}).get('el') for s in rec['sections']])

for e in EX:
    e = dict(e); e.pop('match', None)
    dump(e, os.path.join(D, 'exhibitions', e['slug'] + '.yaml'),
         '# Έκθεση / δράση. groups: artinabox, xaraktiki · draft: true = δεν δημοσιεύεται ακόμα\n')

pages = {k: {L: {'title': v[L]['title'], 'blocks': tidy_blocks(v[L]['blocks'])} for L in ('el', 'en')} for k, v in site['pages'].items()}
dump(pages, os.path.join(D, 'pages.yaml'), '# Σταθερές σελίδες: αρχική, σχετικά, ιδρύτρια\n')
print('εκθέσεις:', len(EX))
