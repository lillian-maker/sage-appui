import json, pathlib, re, statistics

BASE = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = BASE / 'sanbao-upstream'
SRC = REPO / 'apps/sage-shell/src'
def load_json(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))

out = []
def log(s=''): out.append(str(s))

log("=== 1. PRD1 vs PRD2 EXACT PIXEL DIFF DISTRIBUTION ===")
p12 = load_json(BASE / 'prd1-vs-prd2-diff.json')
pairs = p12['pairs']
same = [p for p in pairs if not p['pixel']['sizeMismatch']]
mismatch = [p for p in pairs if p['pixel']['sizeMismatch']]
all_pcts = [p['pixel']['diffPercentage'] for p in pairs]
same_pcts = [p['pixel']['diffPercentage'] for p in same]
log(f"Total={len(pairs)}, sizeMismatch={len(mismatch)}, sameSize={len(same)}")
log(f"ALL: min={min(all_pcts)}, median={round(statistics.median(all_pcts),3)}, mean={round(statistics.mean(all_pcts),3)}, max={max(all_pcts)}")
log(f"SAME_SIZE: min={min(same_pcts)}, median={round(statistics.median(same_pcts),3)}, mean={round(statistics.mean(same_pcts),3)}, max={max(same_pcts)}")
log(f"SAME_SIZE buckets: 0%={sum(1 for x in same_pcts if x==0)}, <1%={sum(1 for x in same_pcts if x<1)}, 1-5%={sum(1 for x in same_pcts if 1<=x<5)}, 5-20%={sum(1 for x in same_pcts if 5<=x<20)}, 20-40%={sum(1 for x in same_pcts if 20<=x<40)}, >=40%={sum(1 for x in same_pcts if x>=40)}")
log("Top 15 SAME-SIZE PRD1 vs PRD2:")
for p in sorted(same, key=lambda x: -x['pixel']['diffPercentage'])[:15]:
    log(f"  {p['matchKey']} ({p['prd1Id']}): {p['pixel']['diffPercentage']}% | reg={p['pixel'].get('regions')} | {p['prd2Title']}")
log("Lowest 10 SAME-SIZE PRD1 vs PRD2:")
for p in sorted(same, key=lambda x: x['pixel']['diffPercentage'])[:10]:
    log(f"  {p['matchKey']} ({p['prd1Id']}): {p['pixel']['diffPercentage']}% | {p['prd2Title']}")
log("Size Mismatch breakdown (prd1Size vs prd2Size):")
vp_combos = {}
for p in mismatch:
    key = f"{p['pixel']['prd1Size']} -> {p['pixel']['prd2Size']}"
    vp_combos[key] = vp_combos.get(key, 0) + 1
log("  combos: " + json.dumps(vp_combos))

log("\n=== 2. PRD1 vs PRD2 SETTINGS & DRAWER SHADOW & TOKEN DETAILS ===")
deep = load_json(BASE / 'prd1-vs-prd2-deep-audit.json')
# Check theme tokens in prd1 vs prd2 DESIGN.md & sage-craft.css
css1 = (BASE / 'raw/prd1/files/sage-craft.css').read_text(encoding='utf-8')
css2 = (BASE / 'raw/prd2/files/sage-craft.css').read_text(encoding='utf-8')
dm1 = (BASE / 'raw/prd1/files/DESIGN.md').read_text(encoding='utf-8')
dm2 = (BASE / 'raw/prd2/files/DESIGN.md').read_text(encoding='utf-8')
log(f"sage-craft.css lines: prd1={len(css1.splitlines())}, prd2={len(css2.splitlines())}")
log(f"DESIGN.md lines: prd1={len(dm1.splitlines())}, prd2={len(dm2.splitlines())}")
# Compare CSS variables inside :root and [data-sage-style="sage"]
vars1 = re.findall(r'--sage-[a-z0-9-]+:\s*[^;]+;', css1)
vars2 = re.findall(r'--sage-[a-z0-9-]+:\s*[^;]+;', css2)
set1, set2 = set(vars1), set(vars2)
log(f"CSS var declarations prd1={len(vars1)}, prd2={len(vars2)}, onlyInPrd1={sorted(set1-set2)[:12]}, onlyInPrd2={sorted(set2-set1)[:12]}")
# Check PRD1 vs PRD2 settings nav counts from deep['summary']
log("PRD1 settingsNavCounts len=" + str(len(deep['summary']['prd1'].get('settingsNavCounts', []))))
log("PRD2 settingsNavCounts len=" + str(len(deep['summary']['prd2'].get('settingsNavCounts', []))))
log("PRD1 settingsNavCounts sample: " + str(deep['summary']['prd1'].get('settingsNavCounts', [])[:5]))
log("PRD2 settingsNavCounts sample: " + str(deep['summary']['prd2'].get('settingsNavCounts', [])[:5]))
# Check raw HTML of PRD1 68 / A13 to verify settings nav items in PRD1
for sc in deep.get('prd1', {}).get('rows', deep.get('prd1', {}).get('items', [])):
    if '68' in sc.get('title', '') or 'A13' in sc.get('title', ''):
        log(f"  PRD1 settings {sc.get('title')}: sNav={sc.get('settingsNavCount')} {sc.get('settingsNavItems')}")

log("\n=== 3. CODE VS PRD2 TOP 25, BOTTOM 15 & KEY TARGETS ===")
c2 = load_json(BASE / 'code-vs-prd2-diff.json')
cscreens = c2['screens']
same_c = [sc for sc in cscreens if not sc['diff'].get('sizeMismatch')]
mismatch_c = [sc for sc in cscreens if sc['diff'].get('sizeMismatch')]
same_c_pcts = [sc['diff']['diffPct'] for sc in same_c]
log(f"Total={len(cscreens)}, sameSize={len(same_c)}, sizeMismatch={len(mismatch_c)}")
log(f"SAME_SIZE Code vs PRD2: min={min(same_c_pcts)}, median={round(statistics.median(same_c_pcts),3)}, mean={round(statistics.mean(same_c_pcts),3)}, max={max(same_c_pcts)}")
log("Top 25 Code vs PRD2 ALL:")
for sc in sorted(cscreens, key=lambda x: -x['diff']['diffPct'])[:25]:
    log(f"  {sc['code']} ({sc['screenId']}): diff={sc['diff']['diffPct']}% | szM={sc['diff']['sizeMismatch']} ({sc['diff']['prd2Size']} vs {sc['diff']['codeSize']}) | reg={sc['diff'].get('regions')} | {sc['label']}")
log("Top 20 SAME-SIZE Code vs PRD2:")
for sc in sorted(same_c, key=lambda x: -x['diff']['diffPct'])[:20]:
    log(f"  {sc['code']} ({sc['screenId']}): diff={sc['diff']['diffPct']}% | reg={sc['diff'].get('regions')} | {sc['label']}")
log("Bottom 15 Code vs PRD2:")
for sc in sorted(cscreens, key=lambda x: x['diff']['diffPct'])[:15]:
    log(f"  {sc['code']} ({sc['screenId']}): diff={sc['diff']['diffPct']}% | szM={sc['diff']['sizeMismatch']} | reg={sc['diff'].get('regions')} | {sc['label']}")

log("\n=== 4. SPECIFIC SCREENS DETAIL (Code vs PRD2 + DOM) ===")
targets = {'03','03b','03c','48','32','32b','55b','70','71','79','80','81','A02','A02b','A08c','A08d','A08e','A08f','A16','A16b','A17','A18b','A20c','68','A13','DS1-A3','DS1-A4'}
for sc in sorted(cscreens, key=lambda x: x['code']):
    if sc['code'] in targets:
        d = sc['domSummary']
        log(f"  [{sc['code']}] sid={sc['screenId']} diff={sc['diff']['diffPct']}% ({sc['diff']['prd2Size']}->{sc['diff']['codeSize']}) reg={sc['diff']['regions']} btns={d['btnBuckets']} flat={d['flatSamples'][:3]} wrap={d['wrappedSamples'][:3]} z0={d['zone0']} radius={d['cssRadiusVar']} footers={len(d['footerChecks'])}(sym={sum(1 for f in d['footerChecks'] if f.get('symmetric'))}) drawer={d['drawer']} modal={d['modal']} sNav={d['settingsNavCount']}")

log("\n=== 5. WHY A08c/d/e/f SHOW SLASH MENU + RED CARD BORDER + A17 WRAP CHECK ===")
for p in (SRC / 'web-harness').rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if any(k in line for k in ('a08c', 'a08e', 'a08f', 'composer-slash', 'slash')):
            log(f"  wh:{p.name}:{i}: {line.strip()[:140]}")
# Also check focus/red outline in harness or main.tsx
for p in (SRC / 'product/app/desktop').rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if 'data-selected' in line or '--sage-brand-border' in line:
            if 'card' in line or 'focus' in line or 'preset' in line or 'workflow' in line or 'expert' in line or 'extension' in line:
                log(f"  red-border:{p.relative_to(SRC)}:{i}: {line.strip()[:120]}")

log("\n=== 6. CHECK MATRIX ONLY_IN_PRD2 vs CODE REPO FILES ===")
# Check matrix doc entries for [待新增]
m2 = (BASE / 'raw/prd2/files/docs/SCREEN_TO_CODE_CONTRACT_MATRIX.md').read_text(encoding='utf-8')
pending_lines = [line for line in m2.splitlines() if '待新增' in line or 'A08f' in line or 'A20c' in line or 'A08e' in line]
log(f"PRD2 matrix [待新增]/A08e/A08f/A20c lines ({len(pending_lines)}):")
for l in pending_lines[:35]:
    log("  " + l[:180])

(BASE / 'scripts/final_tables_summary.txt').write_text('\n'.join(out), encoding='utf-8')
print(f"Wrote {len(out)} lines")
