#!/usr/bin/env python3
"""Build assets/leaders.js from source/Workforce_Leaders_2026_Website_CMS.xlsx (200 honorees, 4 categories x 50).

Profile photos are kept for people who are on the list (assets/people/<id>.jpg, or copied from
source/Profile Pictures/<Full Name>.jpg when one exists) and deleted for people who are not.
Run:  python3 scripts/build_from_cms.py   then   python3 scripts/build_site.py
Needs: pip install openpyxl. The photo copy step uses macOS `sips`.
"""
import json, os, re, subprocess, unicodedata
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, 'source', 'Workforce_Leaders_2026_Website_CMS.xlsx')
OUT = os.path.join(ROOT, 'assets', 'leaders.js')
PEOPLE = os.path.join(ROOT, 'assets', 'people')
PICS = os.path.join(ROOT, 'source', 'Profile Pictures')
CATS = {  # CMS category_slug -> (site key, label)
    'listening-watchlist': ('global', 'Global Workforce Leaders'),
    'contingent-workforce': ('contingent', 'Contingent Workforce Leaders'),
    'rising-stars-disruptors': ('rising', 'Workforce Disruptors & Rising Stars'),
    'ai-workforce-leaders': ('ai', 'AI Workforce Leaders'),
}
nfc = lambda s: unicodedata.normalize('NFC', s or '')


def slug(s):
    s = unicodedata.normalize('NFKD', nfc(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows = list(wb['Honorees_Flat_CMS'].iter_rows(values_only=True))
    head = rows[0]
    data = [dict(zip(head, r)) for r in rows[1:] if r[0]]

    old = {}
    try:  # keep extra fields (company logo path, hq) from the previous build when present
        s = open(os.environ.get('SEED_LEADERS') or OUT, encoding='utf-8').read()
        o = json.loads(s[s.index('{'):s.rindex('}') + 1])
        for k, v in o.items():
            for p in (v if isinstance(v, list) else [x for l in v.values() for x in l]):
                old.setdefault(p['id'], p)
    except Exception:
        pass

    pics = {}
    if os.path.isdir(PICS):
        for f in os.listdir(PICS):
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                pics[slug(os.path.splitext(f)[0])] = f

    out = {k: [] for k, _ in CATS.values()}
    keep, nopic = set(), []
    for r in data:
        key, label = CATS[r['category_slug']]
        pid = r['slug']
        ev = []
        for i in range(1, 6):
            u = r.get(f'evidence_{i}_url')
            if u:
                ev.append({'source': r.get(f'evidence_{i}_title') or '', 'link': u})
        o = old.get(pid, {})
        name = nfc(r['name'])
        p = {'id': pid, 'name': name, 'title': nfc(r['title']), 'company': nfc(r['company']),
             'sector': label, 'category': label, 'catKey': key,
             'about': (r.get('about') or '').strip(), 'linkedin': (r.get('linkedin_url') or '').strip(),
             'articles': [e['link'] for e in ev], 'evidence': ev,
             'companyLogo': o.get('companyLogo', ''), 'companyLogoUrl': r.get('company_logo_url') or o.get('companyLogoUrl', ''),
             'industry': r.get('industry') or '', 'roleLane': r.get('role_lane') or '', 'hq': o.get('hq', ''),
             'last': name.split()[-1]}
        dest = os.path.join(PEOPLE, pid + '.jpg')
        if not (os.path.exists(dest) and os.path.getsize(dest) > 1000):
            f = pics.get(pid) or pics.get(slug(name))
            if f:
                subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '85', '-Z', '800', os.path.join(PICS, f), '--out', dest], capture_output=True)
        if os.path.exists(dest) and os.path.getsize(dest) > 1000:
            p['photo'] = 'assets/people/%s.jpg' % pid
            keep.add(pid + '.jpg')
        else:
            p['photo'] = ''
            nopic.append(name)
        out[key].append(p)
    for k in out:
        out[k].sort(key=lambda p: (p['last'].lower(), p['name'].lower()))

    removed = [f for f in os.listdir(PEOPLE) if f.endswith('.jpg') and f not in keep]
    for f in removed:
        os.remove(os.path.join(PEOPLE, f))
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('/* generated from "Workforce_Leaders_2026_Website_CMS.xlsx" (4 categories x 50) */\nwindow.LEADERS = ' + json.dumps(out, ensure_ascii=False) + ';\n')
    print({k: len(v) for k, v in out.items()}, '| photos kept:', len(keep), '| photos removed:', len(removed), '| no photo:', len(nopic))


if __name__ == '__main__':
    main()
