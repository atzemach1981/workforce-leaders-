# Global Workforce Leaders by Papaya Global: site handoff

Static site, no framework. 1 home page, 4 category pages (`category/`), 200 honoree pages (`leader/`), plus `methodology.html` and `press.html`. All CSS is scoped under `#papaya-lp`. Links use clean URLs (`/`, `/category/<key>`, `/leader/<id>`, `/methodology`, `/press`).

## Folders
| Path | What |
|---|---|
| `index.html`, `category/`, `leader/` | **Generated** by `scripts/build_site.py`. Do not edit by hand. |
| `methodology.html`, `press.html` | Hand-maintained static pages. |
| `assets/site.css`, `assets/site.js` | Shared styling and behaviour. Edit these. |
| `assets/leaders.js` | **Generated** data (200 honorees, 4 categories x 50). |
| `assets/people/` | Profile photos, JPEGs up to 800px, named `<id>.jpg`. People without a photo get a gradient with initials. |
| `assets/logos/strip/`, `assets/logos/companies/` | Logo strip on the home page, company logos on honoree pages. |
| `assets/film/` | The 2026 film and its poster frame (home page). |
| `assets/favicon*`, `assets/apple-touch-icon.png` | Tab icons. |
| `assets/nominate-config.js` | HubSpot `portalId` / `formId` for the Nominate for 2027 form (connected to the Papaya HubSpot form). |
| `source/` | Private inputs, never committed: `Workforce_Leaders_2026_Final_200.xlsx` (has emails and CRM data: do not share) and `Profile Pictures/`. |
| `scripts/` | `build_from_final.py` (xlsx -> `assets/leaders.js`, links photos), `build_site.py` (pages). |

## Update flow
1. Update the xlsx in `source/` and/or photos in `assets/people/`.
2. `python3 scripts/build_from_final.py` (needs `pip install openpyxl`), then `python3 scripts/build_site.py` (add `--site-url https://<final-address>` once the domain is live, for share previews).
3. Commit and push, then copy `index.html`, `methodology.html`, `press.html`, `category/`, `leader/`, `assets/` into `public/` of the Lovable repo `global-workforce-honor-roll` and push there.
