import json, pathlib, re

ROOT = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = ROOT / 'sanbao-upstream'
SRC = REPO / 'apps/sage-shell/src'

out = []
def log(s=''): out.append(str(s))

log("=== 1. SENTIMENT + COMPLIANCE GATE USAGE ACROSS ALL FILES ===")
for p in (REPO / 'apps/sage-shell').rglob('*.ts*'):
    if 'node_modules' in p.parts or 'lib' in p.parts:
        continue
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if any(k in line for k in ('store-sentiment-session', 'complianceGate', 'reviewedByLvheng')):
            log(f"  {p.relative_to(REPO)}:{i}: {line.strip()[:120]}")

log("\n=== 2. MAP ALL 22 [待新增] MATRIX ENTRIES TO ACTUAL FILES ===")
m2_txt = (ROOT / 'raw/prd2/files/docs/SCREEN_TO_CODE_CONTRACT_MATRIX.md').read_text(encoding='utf-8')
desktop_files = [str(p.relative_to(SRC)) for p in (SRC / 'product/app/desktop').rglob('*.ts*')]
expected_map_hints = {
    '01b': 'startup-security-gate-modal',
    'A05c': 'sentiment',
    'A07d': 'subrun',
    'A07e': 'guide',
    'A08b': 'action-dock',
    'A08c': 'CommerceDiagnostics',
    'A08d': 'MarketInsights',
    'A08e': 'sentiment',
    'A08f': 'DeterministicCalculator',
    'A11': 'companion',
    'A12': 'offline',
    '21': 'orchestration',
    '48b': 'inbox-channels-drawer',
    '55b': 'excel-diff',
    '16c': 'undo-writeback',
    '32b': 'expert',
    '39b': 'external-kb',
    '56': 'deliverable-to-automation-modal',
    'A16b': 'uninstall',
    'A20c': 'access-plan',
    'A18b': 'mcp-form-v2',
    '77': 'enterprise-governance',
}
for k, hint in expected_map_hints.items():
    matches = [f for f in desktop_files if hint.lower() in f.lower()]
    log(f"  {k}: hint={hint} -> {matches}")

log("\n=== 3. VERSION CHECK IN SETTINGS / ABOUT (73, 78) ===")
for p in (SRC / 'product/app/desktop/settings').rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if any(k in line for k in ('0.2.11', '0.2.', 'KUCMBTLGS8', 'explainRefusal', '268435', 'Beta')):
            log(f"  {p.name}:{i}: {line.strip()[:120]}")

log("\n=== 4. CHECK 01b AND 16c FOR /Users/ PATHS OR TECH JARGON IN RENDERED TEXT OR CODE ===")
for code, sid in [('01b', 'node_3123305812205811806'), ('16c', 'node_7974395619070671668'), ('73', 'node_10260211817254257464'), ('78', 'node_16760468328976603022')]:
    for side in ('prd1', 'prd2'):
        f = ROOT / f'raw/{side}/screens/{sid}.html'
        if f.exists():
            txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', f.read_text(encoding='utf-8', errors='ignore')))
            has_users = '/Users/' in txt
            log(f"  {side} {code}: /Users/={has_users}, has_v0211={'0.2.11' in txt}, has_v02={'0.2.' in txt}")

log("\n=== 5. BOX-IN-BOX & MULTI-PRIMARY-CTA AUDIT IN DESKTOP TSX ===")
box_candidates = []
for p in (SRC / 'product/app/desktop').rglob('*.tsx'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    if 'appearance' in p.name or 'inbox' in p.name or 'access-plan' in p.name or 'enterprise' in p.name or 'plugin' in p.name:
        # check multi primary-button in same file
        p_btns = [f"{i}:{l.strip()[:70]}" for i, l in enumerate(txt.splitlines(), 1) if 'primary-button' in l]
        if p_btns:
            log(f"  primary-button in {p.name}: {len(p_btns)} -> {p_btns[:5]}")

log("\n=== 6. CHECK DESKTOP CSS BOX-IN-BOX CANDIDATES ===")
for p in (SRC / 'product/app/desktop').rglob('styles*.ts'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if 'appearance-preview' in line or 'enterprise-card' in line or 'access-plan-' in line or 'inbox-decision' in line:
            if 'border:' in line:
                log(f"  border CSS {p.relative_to(SRC)}:{i}: {line.strip()[:120]}")

(ROOT / 'scripts/remaining_details.txt').write_text('\n'.join(out), encoding='utf-8')
print(f"Wrote {len(out)} lines")
