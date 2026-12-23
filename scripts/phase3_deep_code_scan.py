import json, os, re, pathlib

BASE = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = BASE / 'sanbao-upstream'
SRC = REPO / 'apps/sage-shell/src'

out = []
def log(s=''):
    out.append(str(s))

log("=== 1. PACKAGE.JSON & GATES ===")
pkg = json.loads((REPO / 'package.json').read_text(encoding='utf-8'))
log("root scripts: " + json.dumps(pkg.get('scripts', {}), ensure_ascii=False))
pkg_shell = json.loads((REPO / 'apps/sage-shell/package.json').read_text(encoding='utf-8'))
log("sage-shell scripts: " + json.dumps(pkg_shell.get('scripts', {}), ensure_ascii=False))

log("\n=== 2. A08c/d/e/f SLASH MENU & SCREEN STATES IN STITCH-V2-SCREEN-STATES ===")
s_states = (SRC / 'web-harness/stitch-v2-screen-states.ts').read_text(encoding='utf-8')
for target in ('node_15704219337797919791', 'node_5540989374736749866', 'node_596384768125251580', 'node_3373369438450972353', 'node_8173256241129224395'):
    idx = s_states.find(target)
    if idx != -1:
        snippet = s_states[max(0, idx-120):min(len(s_states), idx+350)]
        log(f"--- {target} ---\n{snippet}")

log("\n=== 3. SEARCH SLASH MENU TRIGGER IN PRODUCT/ OR WEB-HARNESS/ ===")
for p in SRC.rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    if 'slash' in txt.lower() and ('open' in txt.lower() or 'menu' in txt.lower() or 'preset' in txt.lower()):
        for i, line in enumerate(txt.splitlines(), 1):
            if re.search(r'slash.*(?:Open|open|visible|show)|input.*["\']/["\']', line):
                log(f"  {p.relative_to(REPO)}:{i}: {line.strip()}")

log("\n=== 4. EVO-CONTRACTS USAGE IN PRODUCT/ vs APPSERVICE/ vs TEST/ ===")
contracts = [
    'ConnectorInstanceDTO', 'ConnectorSystemCategory', 'inferConnectorSystemCategory',
    'KnowledgeOwnershipScope', 'ExternalSourceRange', 'KnowledgeSelectionIntent',
    'parseKnowledgeSelectionIntent', 'OperationStepReceipt', 'DiagnosticAction',
    'BUSINESS_ACTION_INTENTS', 'MetricCell', 'CommerceDiagnosticsDTO', 'parseCommerceDiagnosticsDTO',
    'MarketInsightItemDTO', 'parseMarketInsightItems', 'ContentReviewReportDTO', 'parseContentReviewReport',
    'reviewOperationState', 'isReviewFullyClear', 'metricValue', 'roasFromBackend',
    'KnowledgeCoverageSummaryDTO', 'parseKnowledgeCoverageSummary',
    'DeterministicCalculatorCardDTO', 'parseDeterministicCalculatorCard',
    'StoreSentimentSessionCardDTO', 'parseStoreSentimentSessionCard',
    'explainRefusal'
]
for sym in contracts:
    hits = {'product': 0, 'appservice': 0, 'main': 0, 'domain': 0, 'web-harness': 0, 'test': 0}
    sample_prod = []
    for p in (REPO / 'apps/sage-shell').rglob('*.ts*'):
        if 'node_modules' in p.parts:
            continue
        rel = p.relative_to(REPO / 'apps/sage-shell')
        txt = p.read_text(encoding='utf-8', errors='ignore')
        if sym in txt:
            if rel.parts[0] == 'test':
                hits['test'] += 1
            elif len(rel.parts) > 1 and rel.parts[1] in hits:
                hits[rel.parts[1]] += 1
                if rel.parts[1] == 'product' and len(sample_prod) < 3:
                    sample_prod.append(str(rel))
    log(f"  {sym}: {hits} | prod_files={sample_prod}")

log("\n=== 5. WRAPPED / SQUASHED BUTTONS & 03/48/A17/70/71/A18b DOM SNAPSHOTS ===")
for code_target, sid in [
    ('03', 'node_7122358522196340610'),
    ('48', 'node_10240129445266952018'),
    ('70', 'node_10953359829098047313'),
    ('71', 'node_10991167580358258042'),
    ('A18b', 'node_16888949328268420410'),
    ('A17', 'node_1185950055283118879'),
    ('A08f', 'node_3373369438450972353'),
    ('A20c', 'node_8173256241129224395'),
]:
    dom_p = BASE / 'dom/code' / f'{sid}.json'
    if not dom_p.exists():
        # find by prefix
        pass
    else:
        d = json.loads(dom_p.read_text(encoding='utf-8'))
        log(f"  DOM {code_target} ({sid}): keys={list(d.keys())}")
        btns = d.get('buttons', [])
        weird = [b for b in btns if b.get('height', 32) <= 23 or b.get('height', 32) >= 44]
        log(f"    totalBtns={len(btns)}, weirdBtns({len(weird)}): {weird[:8]}")
        log(f"    overflowX={d.get('overflowX')}, account={d.get('accountEntry')}, sidebarActive={d.get('sidebarActiveItems')}, zone0={d.get('zone0')}")

log("\n=== 6. CHECK MATRIX ONLY_IN_PRD2 vs CODE REPO STATUS ===")
# Also check screen codes in alignment manifest for ALL PRD2 screens vs phase3a-screen-mapping
c2 = json.loads((BASE / 'code-vs-prd2-diff.json').read_text(encoding='utf-8'))
sids_rendered = {x['screenId']: x for x in c2['screens']}
log(f"Total rendered Code vs PRD2 screens: {len(sids_rendered)}")
# Print exact entries for A08f and A20c and Only_in_PRD2
align = json.loads((BASE / 'screen-alignment-manifest.json').read_text(encoding='utf-8'))
for x in align['onlyInPrd2']:
    sid = x['id']
    r = sids_rendered.get(sid)
    log(f"  Only_in_PRD2 {x['code']} ({sid}): rendered={'YES' if r else 'NO'}, diff={r.get('diffPct') if r else None}%, title={x['title']}")

log("\n=== 7. CHECK TABULAR-NUMS & MULTI-CTA & BOX-IN-BOX IN PRODUCT/ TSX ===")
tabular_misses = []
box_in_box_css = []
for p in (SRC / 'product').rglob('*.tsx'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    lines = txt.splitlines()
    for i, line in enumerate(lines, 1):
        if re.search(r'<table|className="[^"]*(?:kpi|metric|usage|balance|quota|cost|price|amount)[^"]*"', line):
            block = '\n'.join(lines[max(0, i-1):min(len(lines), i+12)])
            if 'tabular' not in block and 'num' not in block:
                tabular_misses.append(f"{p.relative_to(SRC)}:{i}: {line.strip()[:100]}")
log(f"Potential KPI/table blocks without local tabular-nums class (sample): {len(tabular_misses)}")
for x in tabular_misses[:12]:
    log("  " + x)

for p in (SRC / 'product').rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if 'tabular-nums' in line:
            log(f"  tabular-nums defined/used at {p.relative_to(SRC)}:{i}: {line.strip()[:100]}")

out_p = BASE / 'scripts/deep_code_scan_summary.txt'
out_p.write_text('\n'.join(out), encoding='utf-8')
print(f"Wrote {len(out)} lines to {out_p}")
