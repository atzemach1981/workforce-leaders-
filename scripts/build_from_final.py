#!/usr/bin/env python3
"""Build assets/leaders.js + assets/people/*.jpg from the final site data.

  python3 scripts/build_from_final.py            # reads source/Workforce_Leaders_Final_Site_Data.xlsx + source/"Profile Pictures"/

Sheet "Final" is the source of truth (one row per person: Name, Title, Company, Sector, LinkedIn, Site profile, Article 1-4).
Name, title, company, focus and LinkedIn come from the sheet. The longer "about" text is carried over
from the existing leaders.js (the sheet has no about column). Photos come from "Profile Pictures/<Full Name>.jpg",
resized to 800px into assets/people/<id>.jpg; if a person has no file there, an older photo is kept.
Emails, CRM status and QA/internal columns are NOT exported. Then run scripts/build_site.py.
Requires: openpyxl.
"""
import html, json, os, re, subprocess, sys, unicodedata
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_leaders import slug, list_key, REGIONS, ROOT

XLSX = os.path.join(ROOT, "source", "Workforce_Leaders_Final_Site_Data.xlsx")
PICS = os.path.join(ROOT, "source", "Profile Pictures")
OUT = os.path.join(ROOT, "assets", "leaders.js")
PEOPLE = os.path.join(ROOT, "assets", "people")
SUFFIX = re.compile(r",?\s*(ph\.?d\.?|mba|cpa|phr|sphr|shrm-?\w*|esq\.?)$", re.I)
EXCLUDE = set()  # people deliberately kept off the site (by id)
nfc = lambda s: unicodedata.normalize("NFC", s).strip()


def main():
    ws = openpyxl.load_workbook(XLSX, data_only=True)["Final"]
    rows = list(ws.iter_rows(values_only=True)); ix = {k: i for i, k in enumerate(rows[0])}
    rows = [r for r in rows[1:] if r[ix["Name"]]]
    cell = lambda r, k: (r[ix[k]] or "").strip() if isinstance(r[ix[k]] or "", str) else str(r[ix[k]])

    # exact match only: file stem == Name cell; extension order jpg, jpeg, png, webp
    EXTS = (".jpg", ".jpeg", ".png", ".webp"); files = {}
    for f in sorted(os.listdir(PICS)):
        st, ext = os.path.splitext(f)
        if ext.lower() in EXTS:
            k = nfc(st)
            if k not in files or EXTS.index(ext.lower()) < EXTS.index(os.path.splitext(files[k])[1].lower()): files[k] = f

    out = {"global": [], "rising": [], "watchlist": [], "aiops": {k: [] for k in REGIONS}}
    seen, nopic, fresh = set(), [], 0
    for r in rows:
        name = nfc(r[ix["Name"]]); cat, reg = list_key(cell(r, "Sector"))
        pid = slug(name)
        if pid in EXCLUDE or (cat, reg, pid) in seen: continue
        seen.add((cat, reg, pid))
        clean = SUFFIX.sub("", name)
        arts = [cell(r, "Article %d" % i) for i in (1, 2, 3, 4)]
        p = {"id": pid, "name": name, "title": cell(r, "Title"), "company": cell(r, "Company"),
             "sector": cell(r, "Sector"), "about": html.unescape(cell(r, "Site profile")),
             "linkedin": cell(r, "LinkedIn"), "articles": [a for a in arts if a], "last": clean.split()[-1]}
        f = files.get(name)
        dest = os.path.join(PEOPLE, pid + ".jpg")
        if f:
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", "-Z", "800", os.path.join(PICS, f), "--out", dest], capture_output=True)
            fresh += 1
        elif os.path.exists(dest): os.remove(dest)
        if os.path.exists(dest) and os.path.getsize(dest) > 1000: p["photo"] = "assets/people/%s.jpg" % pid
        else: nopic.append(name)
        (out[cat] if reg is None else out[cat][reg]).append(p)

    key = lambda p: (p["last"].lower(), p["name"].lower())
    for c in ("global", "rising", "watchlist"): out[c].sort(key=key)
    for v in out["aiops"].values(): v.sort(key=key)
    # drop photos nobody references any more
    ref = {p["photo"].split("/")[-1] for c in ("global", "rising", "watchlist") for p in out[c] if "photo" in p} | \
          {p["photo"].split("/")[-1] for v in out["aiops"].values() for p in v if "photo" in p}
    stale = [f for f in os.listdir(PEOPLE) if f.endswith(".jpg") and f not in ref]
    pass
    for f in stale: os.remove(os.path.join(PEOPLE, f))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('/* generated from "%s" */\nwindow.LEADERS = %s;\n' % (os.path.basename(XLSX), json.dumps(out, ensure_ascii=False, separators=(",", ":"))))
    print("lists:", {k: len(out[k]) for k in ("global", "rising", "watchlist")}, {k: len(v) for k, v in out["aiops"].items()})
    print("photos refreshed from folder: %d; removed %d unreferenced photos; no photo: %d %s" % (fresh, len(stale), len(nopic), nopic))


if __name__ == "__main__":
    main()
