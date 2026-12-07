"""Μία φορά (7/12/2026): λίστα συμμετεχόντων Platforms Project 2026 «Χαρτογραφήσεις» (περίπτερο 40)."""
import os, yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')


class Dumper(yaml.SafeDumper):
    pass


Dumper.add_representer(str, lambda d, s: d.represent_scalar('tag:yaml.org,2002:str', s, style='|' if ('\n' in s or len(s) > 100) else None))


def dump(obj, path, header):
    with open(path, 'w', encoding='utf8') as f:
        f.write(header)
        yaml.dump(obj, f, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=100000)


NEW = [  # slug, el, en
    ('fylakti-ventouri', 'Φυλακτή Βεντούρη', 'Fylakti Ventouri'),
    ('garbis-nikos-mikirditsian', 'Γκαρμπής και Νίκος Μικιρντιτσιάν', 'Garbis and Nikos Mikirditsian'),
    ('andreas-katsilieris', 'Ανδρέας Κατσιλιέρης', 'Andreas Katsilieris'),
    ('dimitris-bagiatis', 'Δημήτρης Μπαγιάτης', 'Dimitris Bagiatis'),
    ('eleni-moisidou', 'Ελένη Μωυσίδου', 'Eleni Moisidou'),
    ('michalis-papaioannou', 'Μιχάλης Παπαϊωάννου', 'Mihalis Papaioannou'),
    ('eleni-prokopiou', 'Ελένη Προκοπίου', 'Eleni Prokopiou'),
    ('filio-stamatopoulou', 'Φιλιώ Σταματοπούλου', 'Filio Stamatopoulou'),
    ('konstantina-chasiakou', 'Κωνσταντίνα Χασιάκου', 'Konstantina Hassiakou'),
]
H = '# Μέλος της ομάδας. status: active | past · since/until: χρονιές · photo: διαδρομή στο uploads ή κενό\n'
for i, (slug, el, en) in enumerate(NEW):
    p = os.path.join(D, 'members', slug + '.yaml')
    if os.path.exists(p):
        continue
    dump({'slug': slug, 'order': 200 + i * 10, 'status': 'active', 'since': 2026, 'until': None, 'photo': None,
          'links': [], 'website': None, 'page': None,
          'el': {'name': el, 'quote': '', 'bio': '', 'pageTitle': ''},
          'en': {'name': en, 'quote': '', 'bio': '', 'pageTitle': ''}, 'sections': []}, p, H)

p = os.path.join(D, 'members', 'elissavet-dionysopoulou.yaml')
if not os.path.exists(p):
    dump({'slug': 'elissavet-dionysopoulou', 'order': 1, 'status': 'founder', 'since': 2020, 'until': None,
          'photo': '2026/09/IMG_20211203_150446_285.webp',
          'links': ['https://www.facebook.com/elizabeth.dionyssopoulou', 'https://www.instagram.com/elizabethdionyssopoulou/'],
          'website': None, 'page': None,
          'el': {'name': 'Ελισσάβετ Διονυσοπούλου', 'quote': '', 'bio': '', 'pageTitle': ''},
          'en': {'name': 'Elissavet Dionysopoulou', 'quote': '', 'bio': '', 'pageTitle': ''}, 'sections': []}, p,
         '# Ιδρύτρια (status: founder): η σελίδα της είναι η «Η Ψυχή της Ομάδας» (data/pages.yaml → founder)\n')

# σειρά όπως στο έντυπο
ORDER = ['archontoula-athanasiou', 'anastasis-argyropoulos', 'maria-aretaki', 'aundrea-bell', 'fylakti-ventouri',
         'konstantina-georgala-grigoriou', 'garbis-nikos-mikirditsian', 'elissavet-dionysopoulou', 'ioanna-douma',
         'foteini-efstathiou', 'ioanna-karantzi', 'andreas-katsilieris', 'elina-kechagiadaki', 'mairi-kotzampougiouk',
         'nikos-lampropoulos', 'eleni-mavronikola', 'dimitris-bagiatis', 'athanasios-beroutsos', 'eleni-moisidou',
         'konstantinos-panagiotopoulos-michalas', 'michalis-papaioannou', 'maria-papakonstantinou', 'eleni-prokopiou',
         'filio-stamatopoulou', 'despoina-syregkou', 'efi-terzi', 'konstantina-chasiakou']
p = os.path.join(D, 'exhibitions', '2026-platforms-project-xartografiseis.yaml')
e = yaml.safe_load(open(p, encoding='utf8'))
e['participants'] = ORDER
e['venue'] = {'el': 'Περίπτερο 40 · Καπνεργοστάσιο της Βουλής των Ελλήνων, Αθήνα',
              'en': 'Booth 40 · Tobacco Factory – Hellenic Parliament, Athens'}
dump(e, p, '# Έκθεση / δράση. groups: artinabox, xaraktiki · draft: true = δεν δημοσιεύεται ακόμα\n')
print('συμμετέχοντες:', len(ORDER), '· νέα μέλη:', len(NEW))
