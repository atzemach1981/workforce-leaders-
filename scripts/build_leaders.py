#!/usr/bin/env python3
"""Build assets/leaders.js (the page's data) from the leaders spreadsheet.

    python3 scripts/build_leaders.py                      # rebuild from the main xlsx
    python3 scripts/build_leaders.py --download           # also fetch missing photos (needs curl; resizes with sips on macOS)
    python3 scripts/build_leaders.py --photos-xlsx missing-photos.xlsx --download

Requires: pip install openpyxl

Only public-facing fields are written (name, title, company, focus, about, LinkedIn URL, photo path).
Emails, CRM status and every other column in the spreadsheet are deliberately NOT exported.
"""
import argparse, json, os, re, subprocess, sys, unicodedata

try:
    import openpyxl
except ImportError:
    sys.exit("openpyxl is missing: pip install openpyxl")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# spreadsheet "Source (List Name)" prefix -> (category, region)
LISTS = [
    ("50 Global Workforce", ("global", None)),
    ("Rising Stars", ("rising", None)),
    ("Global Workforce Leaders Listening", ("watchlist", None)),
    ("AI Industry", ("aiops", "global")),
    ("Israel:", ("aiops", "israel")),
    ("APAC:", ("aiops", "apac")),
    ("Northern Europe:", ("aiops", "neurope")),
    ("GCC:", ("aiops", "gcc")),
    ("Latin America:", ("aiops", "latam")),
]
REGIONS = ["global", "israel", "apac", "neurope", "gcc", "latam"]
ABOUT_MAX = 600  # characters of the LinkedIn "about" text shown in the popup


def slug(text):
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def list_key(source):
    for prefix, key in LISTS:
        if source.startswith(prefix):
            return key
    raise SystemExit("Unknown list name in spreadsheet: %r (add it to LISTS)" % source)


def trim(text, n=ABOUT_MAX):
    t = re.sub(r"[ \t]+", " ", (text or "").replace("\r", "")).strip()
    t = re.sub(r"\n{2,}", "\n", t)
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",;:-") + "…"


def read_rows(path, sheet=None):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet] if sheet else wb.active
    rows = list(ws.iter_rows(values_only=True))
    ix = {k: i for i, k in enumerate(rows[0])}
    return rows[1:], ix


def photo_path(pid):
    return os.path.join(ROOT, "assets", "people", pid + ".jpg")


def download(pid, url):
    """Fetch one photo with curl, shrink it to 800px JPEG (sips on macOS). Returns True on success."""
    dest = photo_path(pid)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".tmp"
    r = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0", "-o", tmp, "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    if r.stdout.strip() != "200":
        if os.path.exists(tmp): os.remove(tmp)
        return False
    ok = subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", "-Z", "800", tmp, "--out", dest],
                        capture_output=True).returncode == 0
    os.remove(tmp)
    if not ok and os.path.exists(dest): os.remove(dest)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default=os.path.join(ROOT, "Global leaders awards to Amit T.xlsx"))
    ap.add_argument("--photos-xlsx", help="sheet with Name / File name to use / Photo (URL) columns for people missing a photo")
    ap.add_argument("--download", action="store_true", help="download photos that are not in assets/people yet")
    ap.add_argument("--sheet", help='worksheet to read (default: the active one), e.g. "Main- Only with LI"')
    ap.add_argument("--out", default=os.path.join(ROOT, "assets", "leaders.js"))
    a = ap.parse_args()

    rows, ix = read_rows(a.xlsx, a.sheet)

    # Site Status mode (present in the Apify enrichment sheet):
    #   "Delete from the website"       -> dropped
    #   "Already on the website"        -> kept exactly as it is in the current leaders.js (rebuilt from the row only if missing there)
    #   "Add to complete the 50 (new)"  -> built from the row (name F, title I, company M, LinkedIn O, photo AC/AD)
    #   empty                           -> ignored
    # Keep Old Title = "Yes" (column AK): the displayed title is locked to column I (Title).
    status_mode = "Site Status" in ix
    DELETE, ALREADY, ADD = "Delete from the website", "Already on the website", "Add to complete the 50 (new)"
    existing = {}
    if status_mode and os.path.exists(a.out):
        m = re.search(r"window\.LEADERS\s*=\s*(\{.*\});", open(a.out, encoding="utf-8").read(), re.S)
        if m:
            old = json.loads(m.group(1))
            for c in ("global", "rising", "watchlist"):
                for p in old.get(c, []): existing[(c, None, p["id"])] = p
            for rg, lst in old.get("aiops", {}).items():
                for p in lst: existing[("aiops", rg, p["id"])] = p

    def row_status(r):
        return (r[ix["Site Status"]] or "").strip() if status_mode else ADD

    def keep_title(r):
        return status_mode and str(r[ix.get("Keep Old Title (Apify title not relevant)", -1)] or "").strip().lower() == "yes"

    # 1) optional photo downloads (only for files that do not exist yet)
    if a.download:
        wanted = {}
        for r in rows:
            if row_status(r) in ("", DELETE):
                continue
            name = (r[ix["Full Name"]] or "").strip()
            url = r[ix["profilePicture/url"]] or r[ix["photo"]]
            if name and url and str(url).startswith("http"):
                wanted.setdefault(slug(name), str(url).strip())
        if a.photos_xlsx:
            prow, pix = read_rows(a.photos_xlsx)
            for r in prow:
                fn, url = r[pix["File name to use"]], r[pix["Photo"]]
                if fn and isinstance(url, str) and url.startswith("http"):
                    wanted[fn[:-4]] = url.strip()
        todo = {k: v for k, v in wanted.items() if not os.path.exists(photo_path(k))}
        failed = [k for k, v in todo.items() if not download(k, v)]
        print("photos: %d requested, %d failed %s" % (len(todo), len(failed), failed[:10]))

    # 2) data
    out = {"global": [], "rising": [], "watchlist": [], "aiops": {k: [] for k in REGIONS}}
    seen = set()
    stats = {"deleted": 0, "ignored": 0, "already": 0, "already_rebuilt": 0, "added": 0, "title_locked": 0}
    for r in rows:
        name = (r[ix["Full Name"]] or "").strip()
        if not name:
            continue
        st = row_status(r)
        if status_mode and st == DELETE:
            stats["deleted"] += 1; continue
        if status_mode and st not in (ALREADY, ADD):
            stats["ignored"] += 1; continue
        cat, reg = list_key(r[ix["Source (List Name)"]])
        pid = slug(name)
        if (cat, reg, pid) in seen:  # same person listed twice in one list
            continue
        seen.add((cat, reg, pid))
        if status_mode and st == ALREADY and (cat, reg, pid) in existing:
            p = dict(existing[(cat, reg, pid)]); stats["already"] += 1
            if keep_title(r):
                p["title"] = (r[ix["Title"]] or "").strip(); stats["title_locked"] += 1
            (out[cat] if reg is None else out[cat][reg]).append(p)
            continue
        if status_mode:
            stats["added" if st == ADD else "already_rebuilt"] += 1
            if keep_title(r): stats["title_locked"] += 1
        p = {
            "id": pid, "name": name,
            "title": (r[ix["Title"]] or "").strip(), "company": (r[ix["Company"]] or "").strip(),
            "focus": (r[ix["Focus"]] or "").strip(), "about": trim(r[ix["about"]]),
            "linkedin": (r[ix["LinkedIn URL"]] or "").strip(),
            "last": (r[ix["Last Name"]] or name.split()[-1]).strip(),
        }
        f = photo_path(pid)
        if os.path.exists(f) and os.path.getsize(f) > 1000:
            p["photo"] = "assets/people/%s.jpg" % pid
        (out[cat] if reg is None else out[cat][reg]).append(p)

    key = lambda p: (p["last"].lower(), p["name"].lower())
    for c in ("global", "rising", "watchlist"):
        out[c].sort(key=key)
    for v in out["aiops"].values():
        v.sort(key=key)

    with open(a.out, "w", encoding="utf-8") as f:
        f.write('/* generated from "%s" */\nwindow.LEADERS = %s;\n'
                % (os.path.basename(a.xlsx), json.dumps(out, ensure_ascii=False, separators=(",", ":"))))

    people = {}
    for c in ("global", "rising", "watchlist"):
        for p in out[c]: people.setdefault(p["id"], p)
    for v in out["aiops"].values():
        for p in v: people.setdefault(p["id"], p)
    if status_mode: print("site status:", stats)
    print("wrote %s: %d unique people, %d with a photo" % (a.out, len(people), sum("photo" in p for p in people.values())))


if __name__ == "__main__":
    main()
