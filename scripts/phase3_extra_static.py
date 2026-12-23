import json, pathlib, re
from PIL import Image
import numpy as np

ROOT = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = ROOT / 'sanbao-upstream'
SRC = REPO / 'apps/sage-shell/src'

out = []
def log(s=''): out.append(str(s))

log("=== 1. SENTIMENT WORKFLOW CARD & A08e / A08f WIRING ===")
for p in (SRC).rglob('*.ts*'):
    txt = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(txt.splitlines(), 1):
        if any(k in line for k in ('SessionSentimentWorkflowCard', 'store-sentiment-session', 'DeterministicCalculatorCard', 'ContentReviewComplianceGate', 'reviewedByLvheng')):
            log(f"  {p.relative_to(SRC)}:{i}: {line.strip()[:130]}")

log("\n=== 2. PRD2 MATRIX [待新增] vs REAL FILES IN SANBAO ===")
m2 = (ROOT / 'raw/prd2/files/docs/SCREEN_TO_CODE_CONTRACT_MATRIX.md').read_text(encoding='utf-8')
pending = []
for line in m2.splitlines():
    if '[待新增]' in line:
        cols = [c.strip() for c in line.split('|')[1:-1]]
        if len(cols) >= 3:
            pending.append((cols[0], cols[1], cols[2]))
log(f"Total [待新增] entries in PRD2 matrix: {len(pending)}")
prod_files = {str(p.relative_to(SRC)): p for p in SRC.rglob('*.ts*')}
for scr, path_col, desc in pending:
    m = re.search(r'`\[待新增\]\s*([^`]+)`', path_col)
    expected = m.group(1) if m else path_col
    exists_exact = expected in prod_files
    log(f"  {scr[:45]} | expected={expected} | exists_exact={exists_exact}")

log("\n=== 3. PRD1 vs PRD2 ENGINEERING DOCS & MATRIX DIFF ===")
d1_list = sorted([str(p.relative_to(ROOT / 'raw/prd1/files')) for p in (ROOT / 'raw/prd1/files').rglob('*') if p.is_file()])
d2_list = sorted([str(p.relative_to(ROOT / 'raw/prd2/files')) for p in (ROOT / 'raw/prd2/files').rglob('*') if p.is_file()])
log(f"PRD1 files ({len(d1_list)}): {d1_list}")
log(f"PRD2 files ({len(d2_list)}): {d2_list}")
log(f"Only in PRD1 files: {sorted(set(d1_list) - set(d2_list))}")
log(f"Only in PRD2 files: {sorted(set(d2_list) - set(d1_list))}")

# Check canvas text blocks
for side in ('prd1', 'prd2'):
    cdir = ROOT / f'raw/{side}/files/.canvas'
    if cdir.exists():
        cfiles = sorted([str(p.relative_to(cdir)) for p in cdir.rglob('*') if p.is_file()])
        log(f"  {side} .canvas files ({len(cfiles)}): {cfiles}")

log("\n=== 4. DESIGN.md SECTIONS & C1-C9 RULINGS COMPARISON ===")
dm1 = (ROOT / 'raw/prd1/files/DESIGN.md').read_text(encoding='utf-8')
dm2 = (ROOT / 'raw/prd2/files/DESIGN.md').read_text(encoding='utf-8')
dm_repo = (REPO / 'apps/sage-shell/DESIGN.md').read_text(encoding='utf-8')
h1 = [l for l in dm1.splitlines() if l.startswith('#')]
h2 = [l for l in dm2.splitlines() if l.startswith('#')]
hr = [l for l in dm_repo.splitlines() if l.startswith('#')]
log(f"DESIGN.md headings count: prd1={len(h1)}, prd2={len(h2)}, repo={len(hr)}")
log("Only in PRD2 DESIGN.md headings: " + str([x for x in h2 if x not in h1]))
log("Only in PRD1 DESIGN.md headings: " + str([x for x in h1 if x not in h2]))

log("\n=== 5. ELECTRON APP13 REGIONS & CONTROL RATIO REASONS ===")
s13 = json.loads((ROOT / 'live-electron/app13/app-pages-13-summary.json').read_text())
for sc in s13['screens']:
    cp = ROOT / 'live-electron/app13' / f"compare-{sc['id']}.json"
    info = {}
    if cp.exists():
        cd = json.loads(cp.read_text())
        info = {
            'verdict': cd.get('verdict'),
            'threshold': cd.get('threshold'),
            'control': cd.get('control'),
            'alignmentRatio': cd.get('alignmentRatio'),
        }
    # Compute full pixel diff % between Electron candidate and PRD2 baseline
    cand_p = ROOT / 'live-electron/app13' / f"candidate-{sc['id']}.png"
    base_p = ROOT / 'live-electron/app13' / f"baseline-{sc['id']}.png"
    prd2_p = ROOT / 'renders/prd2' / f"{sc['screenId']}.png"
    dp_b = None
    if cand_p.exists() and base_p.exists():
        a1 = np.asarray(Image.open(cand_p).convert('RGB'), dtype=np.int16)
        a2 = np.asarray(Image.open(base_p).convert('RGB'), dtype=np.int16)
        dp_b = round(float((np.abs(a1 - a2).max(axis=2) > 10).mean() * 100), 3)
    log(f"  {sc['id']} ({sc['appPage']} -> {sc['screenId']}): candVsBase={dp_b}% | {json.dumps(info, ensure_ascii=False)}")

log("\n=== 6. BANNED OFFICIAL-SOURCE & JARGON SCAN IN PRODUCT CODE ===")
banned_terms = [
    'nexscope', 'dsh-plugin', 'experimental-translator', '社区市场', '社区扩展', '社区已安装',
    'ppt_generator', 'sheet_processor', 'mcp:github', 'mcp:shopify_admin', 'mcp:amazon_sp_api', 'mcp:exa_search',
    'requestId', 'Case Control', 'Skills装配', 'kb-agent-qa', 'NativeAgent知识库', 'JSON 导入',
]
for term in banned_terms:
    hits = []
    for p in (SRC / 'product').rglob('*.ts*'):
        txt = p.read_text(encoding='utf-8', errors='ignore')
        if term in txt:
            for i, line in enumerate(txt.splitlines(), 1):
                if term in line:
                    hits.append(f"{p.relative_to(SRC)}:{i}")
    log(f"  term '{term}': {len(hits)} hits -> {hits[:6]}")

log("\n=== 7. ONLY_IN_PRD1 (9) & ONLY_IN_PRD2 (7) COMPONENT/ROUTE AUDIT ===")
align = json.loads((ROOT / 'screen-alignment-manifest.json').read_text())
for grp in ('onlyInPrd1', 'onlyInPrd2'):
    log(f"  [{grp}]")
    for item in align[grp]:
        sid = item['id']
        side = 'prd1' if grp == 'onlyInPrd1' else 'prd2'
        dom_f = ROOT / f'dom/{side}/{sid}.json'
        text_preview = ''
        if (ROOT / f'raw/{side}/screens/{sid}.html').exists():
            html = (ROOT / f'raw/{side}/screens/{sid}.html').read_text(encoding='utf-8', errors='ignore')
            body_m = re.search(r'<body[^>]*>(.*)</body>', html, re.S)
            raw_txt = re.sub(r'<[^>]+>', ' ', body_m.group(1) if body_m else html)
            raw_txt = re.sub(r'\s+', ' ', raw_txt).strip()
            text_preview = raw_txt[:220]
        log(f"    {item['code']} | {sid} | {item['viewport']} | {item['title']} | preview={text_preview}")

(ROOT / 'scripts/extra_static_summary.txt').write_text('\n'.join(out), encoding='utf-8')
print(f"Wrote {len(out)} lines")
