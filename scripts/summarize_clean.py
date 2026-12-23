import json, pathlib, re, statistics

BASE = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = BASE / 'sanbao-upstream'
SRC = REPO / 'apps/sage-shell/src'
def load_json(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))

out = []
def log(s=''): out.append(str(s))

log("=== A. PRD1 vs PRD2 DEEP AUDIT FILTERED SUMMARY ===")
deep = load_json(BASE / 'prd1-vs-prd2-deep-audit.json')
for side in ('prd1', 'prd2'):
    s = deep['summary'][side]
    log(f"[{side}]")
    for k, v in s.items():
        if isinstance(v, list):
            log(f"  {k}: count={len(v)} sample={v[:4]}")
        else:
            log(f"  {k}: {v}")

log("\n=== B. PRD1 vs PRD2 PIXEL DIFF BREAKDOWN ===")
p12 = load_json(BASE / 'prd1-vs-prd2-diff.json')
pairs = p12['pairs']
log("pair sample keys: " + str(list(pairs[0].keys())))
log("pair[0]: " + json.dumps(pairs[0], ensure_ascii=False))
valid_pairs = [p for p in pairs if p.get('diffPct') is not None]
mismatch_pairs = [p for p in pairs if p.get('sizeMismatch')]
same = [p for p in valid_pairs if not p.get('sizeMismatch')]
pcts = [p['diffPct'] for p in valid_pairs]
same_pcts = [p['diffPct'] for p in same]
log(f"totalPairs={len(pairs)}, validDiff={len(valid_pairs)}, sizeMismatch={len(mismatch_pairs)}, sameSize={len(same)}")
if pcts:
    log(f"ALL_VALID: min={min(pcts)}, median={round(statistics.median(pcts),3)}, mean={p12['meanDiffPct']}, max={p12['maxDiffPct']}")
if same_pcts:
    log(f"SAME_SIZE: min={min(same_pcts)}, median={round(statistics.median(same_pcts),3)}, mean={round(statistics.mean(same_pcts),3)}, max={max(same_pcts)}")
    log(f"SAME_SIZE buckets: 0%={sum(1 for x in same_pcts if x==0)}, <1%={sum(1 for x in same_pcts if x<1)}, 1-5%={sum(1 for x in same_pcts if 1<=x<5)}, 5-20%={sum(1 for x in same_pcts if 5<=x<20)}, >=20%={sum(1 for x in same_pcts if x>=20)}")
log("Top 15 SAME-SIZE PRD1 vs PRD2 diffs:")
for p in sorted(same, key=lambda x: -x['diffPct'])[:15]:
    log(f"  {p.get('code')} ({p.get('prd1Id')} / {p.get('prd2Id')}): {p['diffPct']}% | reg={p.get('regions') or p.get('regionDiffPct')} | {p.get('prd1Title')}")
log("All SIZE-MISMATCH sample (first 10):")
for p in mismatch_pairs[:10]:
    log(f"  {p.get('code')}: diff={p.get('diffPct')}% | p1={p.get('prd1Size') or p.get('prd1Viewport')} vs p2={p.get('prd2Size') or p.get('prd2Viewport')} | {p.get('prd1Title')}")

log("\n=== C. PHASE 3A STATIC AUDIT ===")
s3a = load_json(BASE / 'phase3a-static-audit.json')
for k, v in s3a.items():
    if isinstance(v, list):
        log(f"  {k} (len={len(v)}):")
        for item in v[:20]:
            log(f"    {item}")
        if len(v) > 20:
            log(f"    ... (+{len(v)-20} more)")
    elif isinstance(v, dict):
        log(f"  {k} (dict len={len(v)}): {json.dumps(v, ensure_ascii=False)[:1500]}")
    else:
        log(f"  {k}: {v}")

log("\n=== D. CODE VS PRD2 PIXEL DIFF SUMMARY & TOP/BOTTOM ===")
c2 = load_json(BASE / 'code-vs-prd2-diff.json')
log("summary: " + json.dumps(c2['summary'], ensure_ascii=False, indent=2))
cscreens = c2['screens']
log("cscreen[0]: " + json.dumps(cscreens[0], ensure_ascii=False))
log("Top 25 Code vs PRD2 diffs:")
for sc in sorted(cscreens, key=lambda x: -(x.get('diffPct') if x.get('diffPct') is not None else -1))[:25]:
    log(f"  {sc.get('code')} ({sc.get('screenId')}): diff={sc.get('diffPct')}% | sizeMismatch={sc.get('sizeMismatch')} | prd2={sc.get('prd2Size') or sc.get('prd2Viewport')} | code={sc.get('codeSize') or sc.get('codeViewport')} | reg={sc.get('regions') or sc.get('regionDiffPct')} | {sc.get('title')}")
log("Bottom 10 Code vs PRD2 diffs:")
for sc in sorted(cscreens, key=lambda x: (x.get('diffPct') if x.get('diffPct') is not None else 999))[:10]:
    log(f"  {sc.get('code')} ({sc.get('screenId')}): diff={sc.get('diffPct')}% | reg={sc.get('regions') or sc.get('regionDiffPct')} | {sc.get('title')}")

log("\n=== E. CODE VS PRD2 KEY TARGETS & DOM DETAILS ===")
targets = {'03','03b','03c','48','32','32b','55b','70','71','79','80','81','A02','A02b','A08c','A08d','A08e','A08f','A16','A16b','A17','A18b','A20c','68','A13','DS1-A3','DS1-A4'}
for sc in cscreens:
    if sc.get('code') in targets:
        sid = sc.get('screenId')
        dom = load_json(BASE / f'dom/code/{sid}.json') if (BASE / f'dom/code/{sid}.json').exists() else {}
        log(f"  [{sc.get('code')}] id={sid} diff={sc.get('diffPct')}% reg={sc.get('regions') or sc.get('regionDiffPct')} btnBuckets={dom.get('btnBuckets')} flat={dom.get('flatSamples',[])[:3]} wrap={dom.get('wrappedSamples',[])[:3]} z0={dom.get('zone0')} sidebar={dom.get('sidebar')} drawer={dom.get('drawer')} modal={dom.get('modal')}")

log("\n=== F. SLASH MENU & RED BORDER ROOT CAUSE IN CODE ===")
for p in SRC.rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if 'composer-slash-menu' in line or 'slashMenu' in line or 'slashVisible' in line:
            log(f"  slash: {p.relative_to(REPO)}:{i}: {line.strip()[:120]}")
        if 'preset' in p.name.lower() and ('"/"' in line or "'/'" in line or 'composerText' in line or 'draft' in line):
            if '/' in line or 'a08' in line.lower():
                log(f"  preset-slash: {p.relative_to(REPO)}:{i}: {line.strip()[:120]}")

log("\n=== G. TABULAR-NUMS COVERAGE CHECK ON NUMERIC UI CONTAINERS ===")
# Check specific TSX files for usage/billing/kpi/metrics/price/credit numbers without tabular-nums CSS coverage
css_tabular_selectors = []
for p in (SRC / 'product').rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for line in txt.splitlines():
        if 'tabular-nums' in line:
            css_tabular_selectors.append(line.strip())
log(f"Total CSS lines declaring tabular-nums in product/: {len(css_tabular_selectors)}")

log("\n=== H. CHECK ELECTRON COMPARE FAILURE DETAIL FOR EXPERTS & INVALID PAGES ===")
for fn in sorted((BASE / 'live-electron/app13').glob('compare-*.json')):
    cd = load_json(fn)
    if cd.get('verdict') != 'passed':
        worst = sorted(cd.get('regions', []), key=lambda r: r.get('ssim', 1))[:5] if isinstance(cd.get('regions'), list) else []
        log(f"  {fn.name}: verdict={cd.get('verdict')} reason={cd.get('reason') or cd.get('verdictReason')} ratio={cd.get('alignmentRatio')} scored={cd.get('regionsScored')} flat={cd.get('regionsFlat')} keys={list(cd.keys())[:15]} worstRegions={worst[:3]}")

(BASE / 'scripts/audit_facts_clean.txt').write_text('\n'.join(out), encoding='utf-8')
print(f"Wrote {len(out)} lines")
