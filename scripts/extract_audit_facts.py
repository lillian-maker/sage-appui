import json, os, re, pathlib, statistics

BASE = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = BASE / 'sanbao-upstream'

def load_json(p):
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)

print("=== 1. AUDIT JSON FILES ===")
for p in sorted(BASE.glob('*.json')):
    d = load_json(p)
    if isinstance(d, dict):
        print(f"{p.name}: dict keys={list(d.keys())[:15]}")
    elif isinstance(d, list):
        print(f"{p.name}: list len={len(d)}")

print("\n=== 2. ALIGNMENT MANIFEST & ONLY_IN_PRD1 / ONLY_IN_PRD2 ===")
align = load_json(BASE / 'screen-alignment-manifest.json')
for k, v in align.items():
    if isinstance(v, list):
        print(f"  {k}: {len(v)}")
    elif isinstance(v, dict):
        print(f"  {k}: keys={list(v.keys())}")
    else:
        print(f"  {k}: {v}")

only1 = align.get('only_in_prd1') or align.get('onlyInPrd1') or align.get('Only_in_PRD1') or []
only2 = align.get('only_in_prd2') or align.get('onlyInPrd2') or align.get('Only_in_PRD2') or []
print("\nOnly_in_PRD1:", json.dumps(only1, ensure_ascii=False, indent=2)[:2500])
print("\nOnly_in_PRD2:", json.dumps(only2, ensure_ascii=False, indent=2)[:2500])

print("\n=== 3. PRD2 VS REPO CROSSCHECK ===")
xc = load_json(BASE / 'prd2-vs-repo-crosscheck.json')
for k, v in xc.items():
    if isinstance(v, (dict, list)):
        print(f"  {k}: len={len(v)}")
        if k in ('summary', 'driftSummary', 'stats') or len(v) < 15:
            print("   ", json.dumps(v, ensure_ascii=False)[:1000])
    else:
        print(f"  {k}: {v}")

print("\n=== 4. PRD1 VS PRD2 DIFF SUMMARY ===")
p12 = load_json(BASE / 'prd1-vs-prd2-diff.json')
if isinstance(p12, dict):
    for k, v in p12.items():
        if isinstance(v, list):
            print(f"  {k}: len={len(v)}")
            if v:
                print("   sample:", json.dumps(v[0], ensure_ascii=False)[:500])
        elif isinstance(v, dict):
            print(f"  {k}: dict len={len(v)} sample_keys={list(v.keys())[:8]}")
        else:
            print(f"  {k}: {v}")

print("\n=== 5. PRD1 VS PRD2 DEEP AUDIT SUMMARY ===")
deep = load_json(BASE / 'prd1-vs-prd2-deep-audit.json')
if isinstance(deep, dict):
    for k, v in deep.items():
        if k == 'screens' or (isinstance(v, (list, dict)) and len(v) > 25):
            print(f"  {k}: len={len(v)}")
        else:
            print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:800]}")

print("\n=== 6. PHASE 3A STATIC AUDIT & SCREEN MAPPING ===")
s3a = load_json(BASE / 'phase3a-static-audit.json')
for k, v in s3a.items():
    if isinstance(v, (list, dict)) and len(v) > 20:
        print(f"  {k}: len={len(v)} sample={json.dumps(v[:2] if isinstance(v, list) else dict(list(v.items())[:2]), ensure_ascii=False)[:400]}")
    else:
        print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:800]}")

m3a = load_json(BASE / 'phase3a-screen-mapping.json')
if isinstance(m3a, dict):
    print("  mapping keys:", list(m3a.keys()))
    for k, v in m3a.items():
        if isinstance(v, list):
            print(f"    {k}: len={len(v)}")
        elif isinstance(v, dict):
            print(f"    {k}: dict len={len(v)}")
        else:
            print(f"    {k}: {v}")
elif isinstance(m3a, list):
    print(f"  mapping list len={len(m3a)} sample={json.dumps(m3a[0], ensure_ascii=False)[:500]}")

print("\n=== 7. CODE VS PRD2 DIFF SUMMARY ===")
c2 = load_json(BASE / 'code-vs-prd2-diff.json')
if isinstance(c2, dict):
    for k, v in c2.items():
        if isinstance(v, list):
            print(f"  {k}: len={len(v)}")
            if v:
                print("   sample:", json.dumps(v[0], ensure_ascii=False)[:500])
        elif isinstance(v, dict):
            print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:1000]}")
        else:
            print(f"  {k}: {v}")

print("\n=== 8. CHECK src/shared/evo-contracts.ts AND DOMAIN CONTRACTS ===")
shared_hits = list(REPO.rglob('*evo-contracts*'))
print("evo-contracts files:", [str(p.relative_to(REPO)) for p in shared_hits])
grep_shared = []
for p in (REPO / 'apps').rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    if 'shared/evo-contracts' in txt or 'evo-contracts' in txt:
        for i, line in enumerate(txt.splitlines(), 1):
            if 'evo-contracts' in line:
                grep_shared.append(f"{p.relative_to(REPO)}:{i}: {line.strip()}")
print("evo-contracts imports:", grep_shared[:25])
print("shared/evo-contracts imports:", [x for x in grep_shared if 'shared/evo-contracts' in x])
