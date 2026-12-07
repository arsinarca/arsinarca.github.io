# arsinarca.com — Art in a Box / Ars In Arca

Στατικό site της εικαστικής ομάδας **Art in a Box**, για φιλοξενία στο GitHub Pages.
Ξεκίνησε ως αντίγραφο του παλιού WordPress site, με τις ίδιες διευθύνσεις σελίδων.

## Δομή

| Φάκελος / αρχείο | Τι είναι |
|---|---|
| `data/members/<slug>.yaml` | Ένα αρχείο ανά μέλος: βιογραφικό, φωτογραφία, σύνδεσμοι, έργα ανά έκθεση. |
| `data/exhibitions/<slug>.yaml` | Ένα αρχείο ανά έκθεση/δράση: τίτλος, ημερομηνίες, χώρος, ομάδα, συμμετέχοντες. |
| `data/pages.yaml` | Αρχική, «Σχετικά με Εμάς», «Η Ψυχή της Ομάδας». |
| `data/*/_ΠΡΟΤΥΠΟ.yaml` | Πρότυπα για νέο μέλος και νέα έκθεση (δεν δημοσιεύονται). |
| `src/style.css`, `src/site.js` | Εμφάνιση, μενού κινητού, γκαλερί, φίλτρο δράσεων. |
| `tools/build.py` | Φτιάχνει το site στο `docs/` και το `ΕΛΛΕΙΨΕΙΣ.md`. |
| `ΕΛΛΕΙΨΕΙΣ.md` | Τι λείπει: φωτογραφίες, βιογραφικά, έργα, κείμενα εκθέσεων. |
| `docs/` | Το έτοιμο site που σερβίρει το GitHub Pages. |
| `_export/uploads/` | Όλες οι εικόνες (πρωτότυπα· δεν ανεβαίνει στο GitHub). |
| `tools/extract.py`, `tools/migrate.py` | Χρησιμοποιήθηκαν μία φορά για τη μεταφορά από το WordPress. |

## Πώς δουλεύει

- Κάθε **έκθεση** έχει δική της σελίδα (`/δράσεις/<slug>/`) με τους συμμετέχοντες και τα έργα τους.
- Η σελίδα **Δράσεις** τις δείχνει όλες ανά χρονιά, με φίλτρο *Art in a Box / Ομάδα Χαρακτικής* (`groups: [artinabox, xaraktiki]`).
- Στη σελίδα κάθε **μέλους** οι συμμετοχές υπολογίζονται αυτόματα από τις εκθέσεις.
- Η **αρχική** δείχνει αυτόματα την πιο πρόσφατη δράση.
- Μέλος που αποχωρεί: `status: past`, `until: <χρονιά>` → μένει στο αρχείο, σε «Προηγούμενα μέλη».
- Μέλος χωρίς φωτογραφία → πλακίδιο με τα αρχικά του. Έκθεση χωρίς αφίσα → το πρώτο έργο της.
- Έκθεση με `draft: true` δεν δημοσιεύεται (χρήσιμο όσο μαζεύεται το υλικό).

## Κάθε χρονιά (π.χ. νέο Platforms Project)

1. Αντέγραψε το `data/exhibitions/_ΠΡΟΤΥΠΟ.yaml` → `2027-platforms-project.yaml` και συμπλήρωσε.
2. Βάλε τις εικόνες στο `_export/uploads/2027/09/`.
3. Σε κάθε μέλος που συμμετέχει, πρόσθεσε ενότητα στο `sections` με `exhibition: 2027-platforms-project`.
4. `python3 tools/build.py` → κοίτα το `ΕΛΛΕΙΨΕΙΣ.md` για ό,τι λείπει.
5. commit & push.

Χρειάζεται Python 3 με `pip install pyyaml pillow`.

## Δύο εκδοχές

- **v1** (`docs/`, `tools/build.py`, `src/`): πιστό αντίγραφο του παλιού site.
- **v2** (`site-v2/`, `tools/build2.py`, `src2/`): *Ars in Arca — η πόλη από κουτιά* (3D, Three.js). Τοπικά: διπλό κλικ στο `v2.html`.
  Η 3D σκηνή είναι το `src2/app.js`· το `src2/app.bundle.js` (μαζί με το Three.js) φτιάχνεται με
  `npx esbuild src2/app.js --bundle --minify --format=iife --outfile=src2/app.bundle.js` (το GitHub το κάνει μόνο του).

## GitHub (όπως το site της Ψαρρού)

Οργανισμός `arsinarca`, repository `arsinarca.github.io` → https://arsinarca.github.io/ (v1) και /v2/ (v2).
Σε κάθε push το GitHub Actions χτίζει και δημοσιεύει και τις δύο.

1. Μία φορά: Actions → *set up a workflow yourself* → επικόλληση του `tools/github-pages.yml` → Commit.
2. Μία φορά: Settings → Pages → Source: **GitHub Actions**.
3. Από εκεί και πέρα: αλλαγή σε `data/*.yaml` (και από το github.com) → αυτόματη δημοσίευση σε 1–2 λεπτά.
