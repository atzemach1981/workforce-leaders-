# Global Workforce Leaders by Papaya Global: site handoff

Static site, no framework. 1 home page, 4 category pages (`category/`), 444 honoree pages (`leader/`). All CSS is scoped under `#papaya-lp`.

## Folders
| Path | What |
|---|---|
| `index.html`, `category/`, `leader/` | **Generated.** Do not edit by hand. |
| `assets/site.css`, `assets/site.js` | Shared styling and behaviour. Edit these. |
| `assets/leaders.js` | **Generated** data (name, title, company, focus, about, LinkedIn, photo path). |
| `assets/people/` | Profile photos, 800px JPEGs named `<id>.jpg`. Generated from `source/Profile Pictures`. |
| `assets/nominate-config.js` | HubSpot `portalId` / `formId` for the Nominate for 2027 form (still empty). |
| `source/` | Inputs: `Workforce_Leaders_Final_Site_Data.xlsx` (sheet "Site-Ready Data", 9 lists x 50) and `Profile Pictures/<Full Name>.jpg`. The xlsx has emails and CRM data: do not share it. |
| `scripts/` | `build_from_final.py` (data + photos), `stylize_photos.py` + `cutout.swift` (cut people out, soft pastel background (scripts/bg-soft.jpg); macOS only), `build_site.py` (pages), `build_leaders.py` (shared helpers, older Apify flow). |

## Update flow
1. Replace the xlsx and/or photos in `source/`.
2. `python3 scripts/build_from_final.py` (needs `pip install openpyxl`), then `python3 scripts/stylize_photos.py` (needs Pillow, numpy, macOS; overwrites assets/people with the pastel-background versions), then `python3 scripts/build_site.py --site-url https://<final-address>` (the site URL makes share previews work).
3. Upload `index.html`, `category/`, `leader/`, `assets/` together.

## Open
- HubSpot ids for the nominate form (form shows "not connected yet" until set).
- Final site URL.
- 12 people without a photo (initials shown): Louise Dodd, Carrie McDowell, Dikla Yuval, Tammy Sala, Tamim Alkhalifah, Nishidaran Chandran, Moonmoon Varma, Anna Sharkey, Maruf Ahmed, Justin Christian, Ben Thakur, Sanjeev Tirath.
- Sheet column "to remove (Tab)" flags 77 rows "Yes"; ignored because every list is already 50.
- Colour direction vs the Papaya palette: undecided (currently the Papaya palette).

## 2026 CMS source (current)
Data comes from `source/Workforce_Leaders_2026_Website_CMS.xlsx` (200 honorees, 4 categories x 50, evidence trail). Update flow: replace the xlsx (and add photos to `source/Profile Pictures/<Full Name>.jpg`), then `python3 scripts/build_from_cms.py` (needs openpyxl; keeps photos of people still on the list, deletes the rest), then `python3 scripts/build_site.py`. `build_from_final.py` is the old pipeline and is no longer used.
