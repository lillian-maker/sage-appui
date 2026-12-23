import json, os, re, pathlib, statistics
from PIL import Image, ImageChops
import numpy as np

BASE = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = BASE / 'sanbao-upstream'

def load_json(p):
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)

def img_diff_pct(p1, p2):
    if not p1.exists() or not p2.exists():
        return None, None, None
    i1 = Image.open(p1).convert('RGB')
    i2 = Image.open(p2).convert('RGB')
    if i1.size != i2.size:
        return None, i1.size, i2.size
    a1 = np.asarray(i1, dtype=np.int16)
    a2 = np.asarray(i2, dtype=np.int16)
    diff = np.abs(a1 - a2).max(axis=2) > 10
    pct = float(diff.mean() * 100.0)
    return round(pct, 3), i1.size, i2.size

out = []
def log(s=''):
    out.append(str(s))

log("=== 1. ELECTRON APP13 PROBE CROSS-CHECK ===")
probe = load_json(BASE / 'live-electron/app13/probe-results.json')
summary13 = load_json(BASE / 'live-electron/app13/app-pages-13-summary.json')
if isinstance(summary13, dict):
    s_items = summary13.get('results') or summary13.get('pages') or summary13.get('screens') or []
else:
    s_items = summary13
log(f"summary13 type={type(summary13).__name__}, keys={list(summary13.keys()) if isinstance(summary13, dict) else len(summary13)}")
if isinstance(summary13, dict):
    for k, v in summary13.items():
        if k not in ('results', 'pages', 'screens', 'items'):
            log(f"  meta {k}: {v}")
        else:
            s_items = v

for item in probe:
    pid = item['id']
    sid = item.get('screenId')
    cand = BASE / 'live-electron/app13' / f"candidate-{pid}.png"
    base = BASE / 'live-electron/app13' / f"baseline-{pid}.png"
    prd2_p = BASE / 'renders/prd2' / f"{sid}.png" if sid else pathlib.Path('/nonexistent')
    code_p = BASE / 'renders/code' / f"{sid}.png" if sid else pathlib.Path('/nonexistent')
    comp_p = BASE / 'live-electron/app13' / f"compare-{pid}.json"
    comp_info = {}
    if comp_p.exists():
        cd = load_json(comp_p)
        comp_info = {k: cd.get(k) for k in ('verdict', 'ratio', 'alignmentRatio', 'scoredRegions', 'flatRegions', 'regionsTotal', 'meanPixelDiff') if k in cd}
        if not comp_info:
            comp_info = {k: cd.get(k) for k in list(cd.keys())[:8] if not isinstance(cd.get(k), (list, dict))}
    dp_cand_base, sz1, sz2 = img_diff_pct(cand, base)
    dp_cand_prd2, _, _ = img_diff_pct(cand, prd2_p)
    dp_cand_code, _, _ = img_diff_pct(cand, code_p)
    log(f"  {pid} (sid={sid}, page={item.get('appPage')}): comp={comp_info} | candVsBase={dp_cand_base}% | candVsPrd2Render={dp_cand_prd2}% | candVsHarnessCode={dp_cand_code}%")

log("\n=== 2. PRD2 VS REPO CROSSCHECK ===")
xc = load_json(BASE / 'prd2-vs-repo-crosscheck.json')
log("  counts: " + json.dumps(xc.get('counts'), ensure_ascii=False))
log("  extraInOnlinePrd2: " + json.dumps(xc.get('extraInOnlinePrd2'), ensure_ascii=False))
drift_cats = {}
for d in xc.get('driftedItems', []):
    reason = d.get('diffType') or d.get('kind') or str(list(d.keys()))
    drift_cats[reason] = drift_cats.get(reason, 0) + 1
log("  driftedItems count=" + str(len(xc.get('driftedItems', []))) + " sample=" + json.dumps(xc.get('driftedItems', [])[:3], ensure_ascii=False))
log("  designDocs: " + json.dumps(xc.get('designDocs'), ensure_ascii=False)[:1500])

log("\n=== 3. ALIGNMENT MANIFEST ===")
align = load_json(BASE / 'screen-alignment-manifest.json')
log("  counts: " + json.dumps(align.get('counts'), ensure_ascii=False))
log("  onlyInPrd1 (9):")
for x in align.get('onlyInPrd1', []):
    log(f"    {x.get('code')} | {x.get('id')} | {x.get('viewport')} | {x.get('title')}")
log("  onlyInPrd2 (7):")
for x in align.get('onlyInPrd2', []):
    log(f"    {x.get('code')} | {x.get('id')} | {x.get('viewport')} | {x.get('title')}")

log("\n=== 4. PRD1 VS PRD2 PIXEL DIFF STATS ===")
p12 = load_json(BASE / 'prd1-vs-prd2-diff.json')
pairs = p12.get('pairs', [])
pcts12 = [p['diffPct'] for p in pairs if p.get('diffPct') is not None]
same_size_pcts = [p['diffPct'] for p in pairs if p.get('sizeMismatch') is False and p.get('diffPct') is not None]
log(f"  totalPairs={p12.get('totalPairs')}, identical={p12.get('identicalPixelsCount')}, sizeMismatch={p12.get('sizeMismatchCount')}, max={p12.get('maxDiffPct')}, mean={p12.get('meanDiffPct')}")
if pcts12:
    log(f"  median_all={round(statistics.median(pcts12), 3)}, median_same_size={round(statistics.median(same_size_pcts), 3) if same_size_pcts else None}")
    log(f"  same_size_count={len(same_size_pcts)}, exact_0pct_count={sum(1 for x in same_size_pcts if x == 0)}, lt1pct={sum(1 for x in same_size_pcts if x < 1)}, 1_to_5pct={sum(1 for x in same_size_pcts if 1 <= x < 5)}, 5_to_20pct={sum(1 for x in same_size_pcts if 5 <= x < 20)}, ge20pct={sum(1 for x in same_size_pcts if x >= 20)}")
    sorted_12 = sorted(pairs, key=lambda x: -(x.get('diffPct') or -1))
    log("  Top 20 PRD1 vs PRD2 diffPct:")
    for p in sorted_12[:20]:
        log(f"    {p.get('code')} ({p.get('prd1Id')} vs {p.get('prd2Id')}): {p.get('diffPct')}% | sizeMismatch={p.get('sizeMismatch')} ({p.get('prd1Size')} vs {p.get('prd2Size')}) | regions={p.get('regionDiffPct') or p.get('regions')}")
    same_sorted = sorted([p for p in pairs if not p.get('sizeMismatch')], key=lambda x: -(x.get('diffPct') or -1))
    log("  Top 15 SAME-SIZE PRD1 vs PRD2 diffPct:")
    for p in same_sorted[:15]:
        log(f"    {p.get('code')}: {p.get('diffPct')}% | title1={p.get('prd1Title')} | regions={p.get('regionDiffPct') or p.get('regions')}")

log("\n=== 5. PRD1 VS PRD2 DEEP AUDIT SUMMARY ===")
deep = load_json(BASE / 'prd1-vs-prd2-deep-audit.json')
log("  summary: " + json.dumps(deep.get('summary'), ensure_ascii=False, indent=2))
for side in ('prd1', 'prd2'):
    sd = deep.get(side, {})
    log(f"  {side} keys={list(sd.keys())}")
    for k, v in sd.items():
        if k != 'screens' and not isinstance(v, list):
            log(f"    {k}: {v}")
        elif k != 'screens' and isinstance(v, list):
            log(f"    {k}: len={len(v)} sample={v[:3]}")

log("\n=== 6. PHASE 3A STATIC AUDIT & CODE VS PRD2 PIXEL DIFF ===")
s3a = load_json(BASE / 'phase3a-static-audit.json')
for k, v in s3a.items():
    if isinstance(v, list):
        log(f"  s3a.{k} (len={len(v)}): {json.dumps(v[:15], ensure_ascii=False)}")
    elif isinstance(v, dict):
        log(f"  s3a.{k}: {json.dumps(v, ensure_ascii=False)[:1200]}")
    else:
        log(f"  s3a.{k}: {v}")

c2 = load_json(BASE / 'code-vs-prd2-diff.json')
log("  code-vs-prd2 summary: " + json.dumps(c2.get('summary'), ensure_ascii=False, indent=2))
cscreens = c2.get('screens', [])
sorted_c2 = sorted(cscreens, key=lambda x: -(x.get('diffPct') or -1))
log("  Top 25 Code vs PRD2 diffPct:")
for sc in sorted_c2[:25]:
    log(f"    {sc.get('code')} ({sc.get('screenId')}): diff={sc.get('diffPct')}% | prd2={sc.get('prd2Viewport')} | code={sc.get('codeViewport')} | regions={sc.get('regionDiffPct') or sc.get('regions')} | drawer={sc.get('drawerWidth')}")
log("  Bottom 10 Code vs PRD2 diffPct:")
for sc in sorted_c2[-10:]:
    log(f"    {sc.get('code')} ({sc.get('screenId')}): diff={sc.get('diffPct')}% | regions={sc.get('regionDiffPct') or sc.get('regions')}")

log("\n=== 7. SPECIFIC SCREENS INSPECT: A08c/d/e/f, A20c, 70, 71, A18b, A17 ===")
for sc in cscreens:
    if sc.get('code') in ('A08c', 'A08d', 'A08e', 'A08f', 'A20c', '70', '71', 'A18b', 'A17', '03', '03b', '03c', '48', '32', '32b', '55b', '79', '80', '81', 'A16', 'A16b', '68', 'A13'):
        log(f"  [{sc.get('code')}] id={sc.get('screenId')} diff={sc.get('diffPct')}% regions={sc.get('regionDiffPct') or sc.get('regions')} btns={sc.get('btnStats')} wrapped={sc.get('wrappedButtons')} squashed={sc.get('squashedButtons')} account={sc.get('accountEntry')} zone0={sc.get('zone0')}")

out_path = BASE / 'scripts/audit_facts_summary.txt'
out_path.write_text('\n'.join(out), encoding='utf-8')
print(f"Wrote {len(out)} lines to {out_path}")
