# arsinarca.com — Art in a Box / Ars In Arca

Στατικό site της εικαστικής ομάδας **Art in a Box**, αντίγραφο του παλιού WordPress site, για φιλοξενία στο GitHub Pages.

## Δομή

| Φάκελος / αρχείο | Τι είναι |
|---|---|
| `data/site.json` | Όλο το περιεχόμενο (ελληνικά & αγγλικά): σελίδες, μέλη, έργα, γκαλερί. **Εδώ γίνονται οι αλλαγές κειμένων.** |
| `src/style.css`, `src/site.js` | Εμφάνιση και μικρό JavaScript (μενού κινητού, γκαλερί). |
| `tools/build.py` | Φτιάχνει το site στον φάκελο `docs/` από τα παραπάνω. |
| `tools/extract.py` | Μία φορά: μετέτρεψε τις σελίδες του WordPress (`_export/`) σε `data/site.json`. |
| `docs/` | Το έτοιμο site που σερβίρει το GitHub Pages. |
| `_export/` | Το αρχικό υλικό από το WordPress (δεν ανεβαίνει στο GitHub). |

## Αλλαγές

1. Διορθώνεις κείμενο στο `data/site.json` (ή εμφάνιση στο `src/style.css`).
2. Τρέχεις `python3 tools/build.py` (χρειάζεται Python 3 και `pip install pillow`).
3. Κάνεις commit και push· το GitHub Pages ενημερώνεται σε 1–2 λεπτά.

Νέες εικόνες μπαίνουν στο `_export/uploads/<έτος>/<μήνας>/` και αναφέρονται στο `site.json` με τη διαδρομή `έτος/μήνας/όνομα.jpg`.

## GitHub Pages

Settings → Pages → *Deploy from a branch* → `main` / `/docs`. Το αρχείο `docs/CNAME` ορίζει το domain `arsinarca.com`.

Οι διευθύνσεις των σελίδων είναι ίδιες με του παλιού site (π.χ. `/μέλη/ιωάννα-δούμα/`, `/en/team-members/`), οπότε οι παλιοί σύνδεσμοι συνεχίζουν να δουλεύουν.
