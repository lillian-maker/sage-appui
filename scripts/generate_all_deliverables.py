#!/usr/bin/env python3
"""
Phase 4 Deliverable Generator:
Reads all verified Phase 0-3 artifacts and writes:
  1. reports/01-PRD1-vs-PRD2-Full-Comparison.md
  2. reports/02-Sanbao-Code-vs-PRD2-Strict-Audit.md
  3. reports/03-Code-to-PRD1-Delta-Assessment.md
  4. reports/visual-diff-viewer.html
"""
import html as html_lib
import json
import pathlib
import re
import statistics
from datetime import datetime
from PIL import Image
import numpy as np

ROOT = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPO = ROOT / 'sanbao-upstream'
REPORTS_DIR = ROOT / 'reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def load_json(p: pathlib.Path):
    return json.loads(p.read_text(encoding='utf-8'))


def esc_md(s: str) -> str:
    return str(s).replace('|', '\\|').replace('\n', ' ').strip()


def layer_of(code: str, title: str = '') -> str:
    c = code.strip()
    if c.startswith('W'):
        return 'Layer 8 · 网站归档'
    if c in {'82', 'S2-24', 'DS2-Cards'} or c.startswith('DS'):
        if c.startswith('DS1-A') and not c.startswith('DS1-A6'):
            return 'Layer 6 · 账号与设置'
        if c.startswith('DS1-A6') or c.startswith('DS2-') or c.startswith('DS3-'):
            return 'Layer 2 · 会话与交付'
        if c.startswith('DS1-B1') or c.startswith('DS1-B2') or c.startswith('DS1-B4'):
            return 'Layer 5 · 扩展生态'
        if c.startswith('DS1-B3') or c.startswith('DS1-B5'):
            return 'Layer 6 · 账号与设置'
        if c in {'82', 'S2-24'}:
            return 'Layer 0 · 基础规范'
    if c in {'01', '01b', '02', '03', '03b', '03c', '04', 'A04b', '26', '83'}:
        return 'Layer 1 · 启动与入口'
    if c.startswith('A05') or c.startswith('A06') or c.startswith('A07') or c.startswith('A08') or c.startswith('A09') or c.startswith('A10') or c in {'A11', 'A12', '14', '23'}:
        return 'Layer 2 · 会话与交付'
    if c.startswith('A01') and c != 'A01p' or c.startswith('A02') or c in {'A03', 'A04', 'A22', 'A22/A22b', '15', '15b', '16', '16b', '16c', '21', '48', '48b', '54', '55', '55b', '61'}:
        return 'Layer 3 · 工作流与事项'
    if c in {'27', '28', '32', '32b', '33', '39', '39b', '41', '42', '56', '57', '58'}:
        return 'Layer 4 · 专家知识自动化'
    if c in {'A14', 'A14b', 'A15', 'A16', 'A16b', 'A17', 'A18', 'A18b', 'A20', 'A20b', 'A20c', 'A21', 'A21b', 'A01p', '45'}:
        return 'Layer 5 · 扩展生态'
    if c in {'25', '25b', '65', 'A13', 'A13b', '68', '68b', '69', '70', '71', '72', '73', '74', '75', '76', '77', '78', '79', '80', '81'}:
        return 'Layer 6 · 账号与设置'
    if c.startswith('98') or c.startswith('T0') or c in {'99', '101', '104', '105', '106', '107', '108', '109', '110'}:
        return 'Layer 7 · 主题与断点'
    return '其他'


# 1. Load core verified datasets
align = load_json(ROOT / 'screen-alignment-manifest.json')
crosscheck = load_json(ROOT / 'prd2-vs-repo-crosscheck.json')
p12_diff = load_json(ROOT / 'prd1-vs-prd2-diff.json')
p12_deep = load_json(ROOT / 'prd1-vs-prd2-deep-audit.json')
s3a = load_json(ROOT / 'phase3a-static-audit.json')
m3a = load_json(ROOT / 'phase3a-screen-mapping.json')
c2_diff = load_json(ROOT / 'code-vs-prd2-diff.json')
app13_sum = load_json(ROOT / 'live-electron/app13/app-pages-13-summary.json')

# Build Electron pixel comparisons directly from rendered PNGs
electron_rows = []
for sc in app13_sum['screens']:
    pid = sc['id']
    sid = sc['screenId']
    cand_p = ROOT / 'live-electron/app13' / f'candidate-{pid}.png'
    base_p = ROOT / 'live-electron/app13' / f'baseline-{pid}.png'
    code_p = ROOT / 'renders/code' / f'{sid}.png'
    dp_base = None
    dp_code = None
    if cand_p.exists() and base_p.exists():
        i1 = np.asarray(Image.open(cand_p).convert('RGB'), dtype=np.int16)
        i2 = np.asarray(Image.open(base_p).convert('RGB'), dtype=np.int16)
        if i1.shape == i2.shape:
            dp_base = round(float((np.abs(i1 - i2).max(axis=2) > 10).mean() * 100), 3)
    if cand_p.exists() and code_p.exists():
        i1 = np.asarray(Image.open(cand_p).convert('RGB'), dtype=np.int16)
        i3 = np.asarray(Image.open(code_p).convert('RGB'), dtype=np.int16)
        if i1.shape == i3.shape:
            dp_code = round(float((np.abs(i1 - i3).max(axis=2) > 10).mean() * 100), 3)
    electron_rows.append({
        'id': pid,
        'screenId': sid,
        'title': sc['title'],
        'appPage': sc['appPage'],
        'verdict': sc['verdict'],
        'alignmentRatio': sc['alignmentRatio'],
        'controlRatio': sc['controlAlignmentRatio'],
        'regionsScored': sc['regionsScored'],
        'regionsMatched': sc['regionsMatched'],
        'regionsFlat': sc['regionsFlat'],
        'candVsPrd2Pct': dp_base,
        'candVsHarnessPct': dp_code,
        'candidateRel': f'../live-electron/app13/candidate-{pid}.png',
        'baselineRel': f'../live-electron/app13/baseline-{pid}.png',
    })

# Recompute exact HTML-level standalone bg-overlay check for PRD1 and PRD2
def count_standalone_bg_overlay(side: str):
    items = []
    for meta in align['onlyInPrd1' if side == 'prd1' else 'onlyInPrd2'] + [
        {'id': p['prd1Id' if side == 'prd1' else 'prd2Id'], 'code': p['matchKey'], 'title': p['prd1Title' if side == 'prd1' else 'prd2Title']}
        for p in p12_diff['pairs']
    ]:
        sid = meta['id']
        fp = ROOT / f'raw/{side}/screens/{sid}.html'
        if not fp.exists():
            continue
        txt = fp.read_text(encoding='utf-8', errors='ignore')
        aside_m = re.search(r'<aside\b[^>]*>(.*?)</aside>', txt, re.S)
        if not aside_m:
            continue
        aside_html = aside_m.group(1)
        # Find anchors/buttons inside aside having standalone 'bg-overlay' class (not just hover:bg-overlay)
        hits = []
        for m in re.finditer(r'<(?:a|button)\b[^>]*class="([^"]*)"[^>]*>(.*?)</(?:a|button)>', aside_html, re.S):
            cls_tokens = m.group(1).split()
            if 'bg-overlay' in cls_tokens:
                label = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(2))).strip()
                hits.append(label)
        if len(hits) > 1:
            items.append((meta['code'], sid, hits))
    return items

p1_multi_bg = count_standalone_bg_overlay('prd1')
p2_multi_bg = count_standalone_bg_overlay('prd2')

# Read actual Sanbao file mapping for PRD2 matrix [待新增] 22 entries
matrix_pending_verified = [
    ('01b', 'product/app/desktop/client/startup-security-gate-modal.tsx', 'product/app/desktop/ui/startup-security-gate-modal.tsx', '已实现（路径微调至 ui/）'),
    ('A05c', 'product/app/desktop/session/sentiment-quote-card.tsx', 'product/app/desktop/session/session-sentiment-workflow-card.tsx', '已实现（并入 sentiment workflow card）'),
    ('A07d', 'product/app/desktop/session/parallel-subruns-panel.tsx', 'product/app/desktop/session/session-parallel-subruns.tsx', '已实现（路径微调）'),
    ('A07e', 'product/app/desktop/session/first-connector-guide-card.tsx', 'product/app/desktop/composer/first-connect-guide.tsx', '已实现（目录微调至 composer/）'),
    ('A08b', 'product/app/desktop/session/output-contracts-panel.tsx', 'product/app/desktop/session/session-action-dock.tsx', '已实现（并入 ActionDock）'),
    ('A08c', 'product/app/desktop/session/commerce-diagnostics-card.tsx', 'product/app/desktop/session/CommerceDiagnosticsCard.tsx', '已实现（PascalCase 命名）'),
    ('A08d', 'product/app/desktop/session/market-insights-card.tsx', 'product/app/desktop/session/MarketInsightsCard.tsx', '已实现（PascalCase 命名）'),
    ('A08e', 'product/app/desktop/session/sentiment-delivery-gate.tsx', 'product/app/desktop/session/session-sentiment-workflow-card.tsx + content-review-card.tsx', '部分实现 / Harness 缺装配（未传 StoreSentiment 与 complianceGate）'),
    ('A08f', 'product/app/desktop/session/deterministic-calculators-card.tsx', 'product/app/desktop/session/DeterministicCalculatorCard.tsx', '部分实现（仅 2/4 核算卡且缺操作钮）'),
    ('A11', 'product/app/desktop/session/companion-browser-pane.tsx', 'product/app/desktop/session/session-companion-browser.tsx', '已实现（文件名微调）'),
    ('A12', 'product/app/desktop/session/offline-resilience-banner.tsx', 'product/app/desktop/session/session-offline-banner.tsx', '已实现（文件名微调）'),
    ('21', 'product/app/desktop/session/multi-expert-orchestration-view.tsx', 'product/app/desktop/experts/orchestration-page.tsx', '已实现（归入 experts/）'),
    ('48b', 'product/app/desktop/inbox/inbox-channels-drawer.tsx', 'product/app/desktop/inbox/inbox-channels-drawer.tsx', '原路径完全一致'),
    ('55b', 'product/app/desktop/session/excel-diff-panel.tsx', 'product/app/desktop/windows/excel-diff-panel.tsx', '已实现（移至 windows/ 独立审查窗）'),
    ('16c', 'product/app/desktop/workspace/workspace-files-undo-page.tsx', 'product/app/desktop/workspace/undo-writeback-stack.tsx', '已实现（文件名微调）'),
    ('32b', 'product/app/desktop/experts/create-expert-assembly.tsx', 'product/app/desktop/experts/new-expert-wizard-page.tsx', '已实现但形态降级（内页向导而非居中弹窗）'),
    ('39b', 'product/app/desktop/knowledge/external-knowledge-modal.tsx', 'product/app/desktop/knowledge/external-kb-scope-edit.tsx + knowledge-ownership-view.tsx', '已实现（拆分为独立组件）'),
    ('56', 'product/app/desktop/automation/deliverable-to-automation-modal.tsx', 'product/app/desktop/automation/deliverable-to-automation-modal.tsx', '原路径完全一致'),
    ('A16b', 'product/app/desktop/extensions/plugin-uninstall-recovery.tsx', 'product/app/desktop/extensions/plugin-drawer.tsx / installed-plugins-section.tsx', '内容偏航（Harness 仍命中 nexscope 卸载而非 PRD2 恢复流）'),
    ('A20c', 'product/app/desktop/market/store-install-plan-drawer.tsx', 'product/app/desktop/extensions/access-plan-pairing-drawer.tsx', '部分实现（缺四态回执/七维门禁，右框裁切搜索框）'),
    ('A18b', 'product/app/desktop/extensions/connector-config-modal.tsx', 'product/app/desktop/extensions/mcp-form-v2.tsx', '形态偏航（内联展开溢出 900px，非居中模态窗且含 JSON 导入/测试预置）'),
    ('77/79/80/81', 'enterprise-offboarding-page.tsx', 'product/app/desktop/settings/enterprise-governance-views.tsx', 'Wave M4 简化裁减（移除 79 席位表与 80 四行配额明细，改为官网跳转摘要）'),
]

# Helper maps
pairs = p12_diff['pairs']
same_pairs = [p for p in pairs if not p['pixel']['sizeMismatch']]
mismatch_pairs = [p for p in pairs if p['pixel']['sizeMismatch']]
all_p12_pcts = [p['pixel']['diffPercentage'] for p in pairs]
same_p12_pcts = [p['pixel']['diffPercentage'] for p in same_pairs]

cscreens = c2_diff['screens']
csum = c2_diff['summary']
c_same = [s for s in cscreens if not s['diff']['sizeMismatch']]
c_mismatch = [s for s in cscreens if s['diff']['sizeMismatch']]

# Build lookup from screenId to code-vs-prd2 row & m3a row
c_by_sid = {s['screenId']: s for s in cscreens}
m3a_by_sid = {s['screenId']: s for s in m3a['screens']}
p12_by_prd2_sid = {p['prd2Id']: p for p in pairs}

# Compute drawer stats for PRD1 vs PRD2 vs Code
c_drawers = [s for s in cscreens if s['domSummary']['drawer'] is not None]
c_modals = [s for s in cscreens if s['domSummary']['modal'] is not None]

# ==============================================================================
# REPORT 01: 01-PRD1-vs-PRD2-Full-Comparison.md
# ==============================================================================
r1 = []
r1.append('# 01 · SageOS 双原型全量对比与三方基线校验报告（PRD1 vs PRD2）\n')
r1.append(f'- **生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
r1.append('- **PRD1（我方版本）**: Stitch Project `14193097608986504913`（`Remix of SageOS`，全量落盘 **160** 屏 + **31** 份工程与画布资产）')
r1.append('- **PRD2（同伴版本 · 当前代码第一验收真源）**: Stitch Project `11167952065278097692`（`SageOS_APP_V2.0`，全量落盘 **158** 屏 + **32** 份工程与画布资产）')
r1.append(f'- **仓内基线真源**: `Sanbao` `upstream/main` (`{crosscheck["repoCommit"][:12]}`) 下 `assets/stitch-design-system/baseline/2.7/`（已封存 **158** 屏）\n')

r1.append('## 1. 三方交叉校验（线上 PRD2 ↔ 仓内 baseline/2.7 ↔ 线上 PRD1）\n')
r1.append('| 对比维度 | 线上 PRD2 (`11167952065278097692`) | 仓内 `baseline/2.7` (`6193a993`) | 线上 PRD1 (`14193097608986504913`) | 实测结论与漂移根因 |')
r1.append('| :--- | :--- | :--- | :--- | :--- |')
r1.append('| 总画板数 | 158 | 158（`0` 缺失，`0` 多余） | 160 | PRD2 与仓内基线屏幕清单 1:1 吻合；PRD1 多 2 屏（+9 独有 / -7 PRD2 独有） |')
r1.append('| `<body>` 归一化 HTML | 全量 158 屏 | **158 / 158** `normEqual = true` | 0 / 151 完全相等 | 线上 PRD2 与仓内封存基线业务 DOM 主体 **100% 字节一致** |')
r1.append(f'| `<head>` `tailwind.config` | 79 色 Token（+10 扩展色） | 69 色 Token（40 屏未含扩展色） | 69 色 Token | 线上 PRD2 在 **{crosscheck["counts"]["htmlDriftedCount"]} / 158** 屏更新 `<head>` 新增 10 项色板 Token（`disabled` 等），导致仅 40 屏完全一致 |')
r1.append(f'| 视口元数据 (`width × height`) | 82 屏为 `1440×1024` | 索引记录 `1440×900` | 多为 `1440×900` | 线上 PRD2 在 **{crosscheck["counts"]["viewportDriftedCount"]} / 158** 屏出现视口元数据漂移至 `1440×1024` |')
r1.append('| 画布文本规范块 (`.canvas/text/`) | 15 份（新增 `text-4f021e3e.txt` 1,972B） | 未单列此最新增量 | 14 份（无 `text-4f021e3e.txt`） | `text-4f021e3e.txt` 系 PRD2 独有增量指令，锁定 `79–81 / 73 / 78` 至 `Sage v0.2.11` 与 `1440×900` |')
r1.append('| `DESIGN.md` / `sage-craft.css` | 50 色 / 79 Tailwind Token (`590` 行)；`--sage-radius` 在 `:root` 为 `14px` | 46 项键名（含 `radius: 10px` 默认） | 40 色 / 69 Tailwind Token (`580` 行)；`--sage-radius` 在 `:root` 为 `10px` | PRD2 与仓内代码在 `DESIGN.md` 上均有更新，且 PRD2 把 `:root` 与 `sage` 的 `--sage-radius` 互换 |')
r1.append('| 工程文档口径 | `148` App 屏 + `domain/evo-contracts.ts` | 对齐 148 屏 + `domain/evo-contracts.ts` | `122` App 屏 + `shared/evo-contracts.ts` | PRD1 的两份 Markdown 规范文档尚未随画布扩容更新，路径与屏数仍停留在 122 屏旧版 |\n')

r1.append('## 2. 双原型拓扑对齐总览（PRD1 160 ↔ PRD2 158）\n')
r1.append(f'- **Exact_Matched（编号与主体精确配对）**: **{align["counts"]["exactMatched"]}** 组（标题措辞微调 `{align["counts"]["exactMatchedTitleDiffs"]}` 组：`03` vs `03c` 仅同一节点对照特例、`A22`；视口尺寸不一致 `{align["counts"]["exactMatchedViewportDiffs"]}` 组，其中 `1440×900 → 1440×1024` 占 `76` 组）')
r1.append(f'- **Renamed_or_Split（改名/拆分）**: **{align["counts"]["renamedOrSplit"]}** 组')
r1.append(f'- **Only_in_PRD1（仅我方 PRD1 存在）**: **{align["counts"]["onlyInPrd1"]}** 屏（均为 App 端高价值细节态与规范标本板）')
r1.append(f'- **Only_in_PRD2（仅同伴 PRD2 存在）**: **{align["counts"]["onlyInPrd2"]}** 屏（5 张 Web 归档对照 + 2 张核心 App 业务屏 `A08f`、`A20c`）')
r1.append(f'- **全量 151 对渲染图全像素统计**：`min = {min(all_p12_pcts)}%`, `median = {round(statistics.median(all_p12_pcts),3)}%`, `mean = {p12_diff["meanDiffPct"]}%`, `max = {p12_diff["maxDiffPct"]}%`（`sizeMismatch = {len(mismatch_pairs)}`）')
r1.append(f'- **同视口（`{len(same_pairs)}` 组排除 `1440×1024` 尺寸裁切影响后）真实像素差异**：`min = {min(same_p12_pcts)}%`, `median = {round(statistics.median(same_p12_pcts),3)}%`, `mean = {round(statistics.mean(same_p12_pcts),3)}%`, `max = {max(same_p12_pcts)}%`；分布：`0%` = `{sum(1 for x in same_p12_pcts if x==0)}`, `<1%` = `{sum(1 for x in same_p12_pcts if x<1)}`, `1–5%` = `{sum(1 for x in same_p12_pcts if 1<=x<5)}`, `5–20%` = `{sum(1 for x in same_p12_pcts if 5<=x<20)}`, `>=20%` = `{sum(1 for x in same_p12_pcts if x>=20)}`\n')

r1.append('## 3. 重点双向分叉专项裁定表（PRD1 近期 UI 精修 vs PRD2 Wave 8 规范）\n')
r1.append('为方便双版原型合并拍板，下表将两版各自领先的架构与工艺项拆分为独立双列，均附全量扫描实测计数：\n')
r1.append('| 维度 | 我方 PRD1 近期 UI 精修优势项（建议合入代码与最终原型） | 同伴 PRD2 Wave 8 规范与工程化优势项（建议作为功能与真源底线） | 实测差距与建议裁定 |')
r1.append('| :--- | :--- | :--- | :--- |')
r1.append('| 按钮真实高度与 `text-box` 压扁修复 | 显式补齐 `h-8`/`h-9`/`h-7` + `inline-flex`，32px 标准按钮达 **805** 个，被压扁至 `≤23px` 的按钮降至 **167** 个（主要仅剩 `A01` 等标签栏） | 保留 `text-box: trim-both cap alphabetic` 但多数按钮仅 `px-md py-xs`，导致 **739** 个按钮被压扁到 `17–19px`（32px 仅 254 个） | **采纳 PRD1 显式高度**（并收缩代码中 `:is(...)` `text-box` 作用域） |')
r1.append('| 卡片/弹窗/底栏 `border-t` 1:1 对称内边距 | Footer 1:1 上下对称率 **51.1%**（`267 / 522`），局部容器同步更新 `pt` 匹配 `parentPb` | Footer 1:1 上下对称率仅 **29.6%**（`150 / 506`，如 `pt: 12px` 配外层 `p-6` = `24px`） | **采纳 PRD1 对称规范**，并要求全仓强制 `pt === parentPb` |')
r1.append('| 开关 `role="switch"` 与筛选 Chip | 全部 **40 / 40** 个开关 100% 统一为 `36×22px (border:1px, knob:14×14)`；筛选 Chip 大幅收敛 | 开关存在 **6** 种碎片尺寸（`36×20` x15、`40×24` x20、`36×22` x3 等）；滥用主色 Chip `17` 处（PRD1 为 `21` 处） | **开关采纳 PRD1 + 现状代码 (`36×22px`)**；Chip 统一收口为 `aria-pressed` 浅底描边 |')
r1.append('| 侧栏左下角入口与高亮冲突 | `L · 账户与设置`，**137 / 137** 均规范使用 `<button type="button" aria-haspopup="menu">`；独立 `bg-overlay` 多高亮仅 **`5`** 屏（均为 `800px` 窄Rail） | `李 · 账号与设置`，仅 `13 / 16` 带 `haspopup="menu"`（`3` 处缺失属性）；独立 `bg-overlay` 双高亮达 **`20`** 屏（`全部任务` 与选中任务同时高亮） | **高亮/语义采纳 PRD1**（禁双高亮、强制 `haspopup="menu"`）；文案/头像需拍板统一（`L/账户` vs `李/账号`） |')
r1.append('| 色彩令牌与禁用/发丝线 Token | 40 色（Tailwind 69）；禁用态依赖既有中性灰 | **新增 10 项工程级 Token**（`disabled`、`disabled-text`、`divider-hairline`、`action-pressed`、`tag-text` 及 5 套 dark 变体，对应 ADR-0653），共 50 色 / 79 Tailwind Key | **采纳 PRD2 50 色扩展令牌**（代码 `theme-tokens.ts` 已落 46 键基础，可直接合齐） |')
r1.append('| `sage-craft.css` 圆角语义方向 | `:root`（`fashion-editorial` 默认）为 **`10px`**，`[data-sage-style="sage"]` 为 **`14px`** | `:root` 为 **`14px`**，`sage` 反转为 **`10px`**（两主题圆角 Token 对调） | **采纳 PRD1 & 现状代码口径**（`fashion-editorial=10px`、`sage=14px` 与 `T01` 主题卡描述一致） |')
r1.append('| 53 席专家命名与代码/路径红线 | 仍残留幽灵人名「林溪」**53** 屏；`01b`/`16b`/`16c` 仍含 `/Users/` 真实路径（**3** 屏） | 幽灵人名 **0** 屏（全部替换为「天时/地利/人和/衡远/听澜/律衡/明镜/知量」等 53 席标准实名）；`/Users/` 泄露 **0** 屏 | **严格采纳 PRD2 红线清零标准** |')
r1.append('| 设置二级导航与右侧 400px 抽屉 | 设置侧栏未结构化为 `<nav>`（`settingsNavCount=0`）；17 个抽屉全为 `<aside>`（`r=0px`，无真实可见投影） | **20 / 20** 设置页严格收口为 **12 项 `<nav aria-label="设置导航">`** 标准顺序；20 个抽屉（`7 <aside> + 13 <section>`）统一 `400px` 直角无投影 | **采纳 PRD2 12 项设置 `<nav>` 与 `<aside>` 语义标签（避开混用 `<section>`）** |')
r1.append('| 业务完备度与工程真源文档 | 独有 `S2-24`、`A13b` 及 `DS2/DS3` 计费异常/报价过期/全状态板 **9 屏**；但工程文档未更新（写 122 屏 & `shared/evo-contracts.ts`） | 独有 `A08f`（四大确定性核算器）、`A20c`（ADR-0687 接入计划）、`W03b/W06b/W08/W09/W39` 归档及 `.canvas/text/text-4f021e3e.txt` (`v0.2.11`)；文档精确对齐 `148` 屏与 `domain/evo-contracts.ts` | **双向合并**：保留 PRD2 的 `A08f`/`A20c`/文档真源，**吸收 PRD1 的 `A13b`/`S2-24`/`DS2-Cards` 等 9 屏** |\n')

r1.append('## 4. Architecture、业务规则与视觉工艺差异深度拆解\n')
r1.append('1. **Credits 算术口径与账户实体分裂（`65 / A13 / DS1-A6*`）**：PRD1 将当前个人账户命名为 `Lillian Li · 个人`（余额 `3,720 / 5,000 credits` 或 `1,180 / 10,000 credits`），而 PRD2 通过 `text-4f021e3e.txt` 与企业版重构为 `众妙之门 · 企业（Teams 企业版 · 8,000 credits/席/月）`（`可用 6,820 credits，本期已用 1,180 credits`，算术闭环 `6,820 + 1,180 = 8,000`）。代码与团队需确认个人版与企业版双口径如何同时呈现，建议合入 PRD1 的 `A13b` 用量流水与退款明细表。')
r1.append('2. **标题与配对特例（`03` / `03c` 与 `A22`）**：`node_14815701862067649235` 在 PRD1 标题为 `App端 · 03 新建任务（标准稳重主题对比）`，PRD2 为 `App端 · 03c 新建任务（标准 · 稳重主题对照）`，两者 `sage` 主题与 DOM 一致；`node_14072270191307376573` 标题由 `A22 / A22b` 微调表述。')
r1.append('3. **视口锁定（`900px`）与元数据漂移**：在真实 Playwright 无头渲染中，PRD1 (`160` 屏) 与 PRD2 (`158` 屏) **均未出现 `scrollHeight > 900` 的内容溢出（`overflows900 = 0`）**；但 PRD2 有 `87` 组屏幕与 PRD1 声明视口宽高不同（`76` 组 PRD1 为 `1440×900` 而 PRD2 元数据为 `1440×1024`，`3` 组 1280 宽屏、`4` 组 `1440×1024 → 1440×900` 如 `65`），拉高了直接像素比对均值。同视口 `64` 组对比的真实中位像素差为 **9.216%**。')
r1.append('4. **弹窗/抽屉背景遮罩一致性（`DS1-A4` `92.395%`、`45` `71.956%`、`A04` `61.547%`、`32/32b` `58.929%/48.513%`）**：')
r1.append('   - `DS1-A4`：PRD1 为加暗全屏遮罩背景（`~185` 灰阶），PRD2 未压暗背景，造成全图区域差高达 `92.395%`（`sidebarPct=100%`, `mainCanvasPct=82.302%`）。')
r1.append('   - `45`（技能详情抽屉）与 `A04`（1024 窄窗抽屉）：PRD2 给抽屉后方主画布施加了暗色遮罩层（scrim），而 PRD1 为无遮罩背景，导致非抽屉区域差达 `99.5%`，但右侧 400px 抽屉本体像素仅差 `0.099%`（`45`）和 `2.086%`（`A04`）！')
r1.append('   - `32 / 32b`（新建专家向导）：PRD1 使用全屏内页工作台或无遮罩背景，而 PRD2 采用了居中输入弹窗 + 暗色遮罩（同尺寸像素差 `58.929%` / `48.513%`）。\n')

r1.append('## 5. `Only_in_PRD1`（9 屏）与 `Only_in_PRD2`（7 屏）双向清单\n')
r1.append('### 5.1 仅 PRD1 独有（9 屏）\n')
r1.append('| 编号 | Screen ID | 视口 | 标题 | 核心功能与 PRD2 缺失评估 |')
r1.append('| :--- | :--- | :--- | :--- | :--- |')
prd1_notes = {
    'S2-24': '按钮提交锁定（提交中…）与列表/表格异步同步加载骨架规范标本板；PRD2 仅说明“合并于控件矩阵”但未保留独立标本屏。',
    'A13b': '「账户与设置 › 用量明细与退款记录」，含导出明细 CSV、逐笔任务扣费/退款冲正记录表；PRD2 与当前代码均缺失独立子页。',
    'DS3-A05d': '工作流报价卡「报价已过期（30 分钟）与原账户重新报价」异常态；PRD2 仅保留待确认与余额不足态。',
    'DS3-A05e': '工作流报价卡「官网充值到账后余额刷新并继续运行」衔接闭环态。',
    'DS3-A07f': '工作流会话「运行失败 · 解冻预留 credits · 原参数一键重试」态。',
    'DS3-A08f': '工作流会话「部分交付 2/5 · 按实际合格张数计费 · 退回差额 credits」细粒度结算态。',
    'DS3-A10c': '申诉判定结果「成立退款 vs 不成立维持原判」双分支对比展示屏。',
    'DS2-A10d': '申诉已提交后补充证据材料二次弹窗。',
    'DS2-Cards': '会话内工作流卡片 8 大生命周期全状态规范对照板（排队/报价/运行/暂停/完成/取消/失败/申诉）。',
}
for x in align['onlyInPrd1']:
    r1.append(f'| `{x["code"]}` | `{x["id"]}` | {x["viewport"]} | {esc_md(x["title"])} | {prd1_notes.get(x["code"], "")} |')

r1.append('\n### 5.2 仅 PRD2 独有（7 屏）\n')
r1.append('| 编号 | Screen ID | 视口 | 标题 | 业务定位与合入必要性 |')
r1.append('| :--- | :--- | :--- | :--- | :--- |')
prd2_notes = {
    'W08': 'Layer 8 网站端归档：Store 结果页申诉弹窗（与 App 端 A09 口径对齐）。',
    'W09': 'Layer 8 网站端归档：Store 申诉中与判定结果（对应 App 端 A10b + PRD1 DS3-A10c）。',
    'W39': 'Layer 8 网站端归档：报价余额不足拦截。',
    'W06b': 'Layer 8 网站端归档：取消、失败重试与部分交付（与 PRD1 DS3-A07f/A08f 职责互补）。',
    'W03b': 'Layer 8 网站端归档：接入其他 AI 工具一键复制。',
    'A20c': 'App 端核心新功能（ADR-0687）：Store 接入计划核验、五类归口本地复用 vs 新增对照、四态分项回执与七维门禁抽屉。**必须合入并反哺 PRD1。**',
    'A08f': 'App 端核心新功能：四大跨境确定性业务核算卡（毛利保本 ROAS / 头程材积重 / 合规尺寸阈值 / 1688 阶梯采购），含公式版本与缺参琥珀色弃权。**必须合入并反哺 PRD1。**',
}
for x in align['onlyInPrd2']:
    r1.append(f'| `{x["code"]}` | `{x["id"]}` | {x["viewport"]} | {esc_md(x["title"])} | {prd2_notes.get(x["code"], "")} |')

r1.append('\n## 6. 全量 151 组精确配对逐屏像素与 DOM 差异明细表\n')
r1.append('| # | Screen ID | Layer | PRD1 ID / PRD2 ID | 视口对比 | 全图 `diff %` | 侧栏/顶栏/主区/抽屉/底栏 diff% | 关键差异与热力图 |')
r1.append('| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |')
for idx, p in enumerate(sorted(pairs, key=lambda x: (-x['pixel']['diffPercentage'], x['matchKey'])), 1):
    px = p['pixel']
    rg = px.get('regions', {})
    dd = p.get('domDiff', {})
    notes = []
    if px.get('sizeMismatch'):
        notes.append(f'视口:{px["prd1Size"]}→{px["prd2Size"]}')
    if not p.get('sameTitle'):
        notes.append('标题差异')
    if dd.get('banned1') or dd.get('banned2'):
        notes.append(f'禁用词:P1={dd.get("banned1")}/P2={dd.get("banned2")}')
    add_cnt = len(dd.get('addedTextLines', []))
    rem_cnt = len(dd.get('removedTextLines', []))
    if add_cnt or rem_cnt:
        notes.append(f'文本+{add_cnt}/-{rem_cnt}行')
    diff_rel = f'../{p["diffPng"]}'
    reg_str = f'{rg.get("sidebarPct",0)}% / {rg.get("topbarPct",0)}% / {rg.get("mainCanvasPct",0)}% / {rg.get("rightDrawerPct",0)}% / {rg.get("bottomDockPct",0)}%'
    id_col = p['prd1Id'] if p['prd1Id'] == p['prd2Id'] else f'{p["prd1Id"]} / {p["prd2Id"]}'
    r1.append(f'| {idx} | `{p["matchKey"]}` | {layer_of(p["matchKey"], p["prd2Title"])} | `{id_col}` | {px["prd1Size"]} / {px["prd2Size"]} | **{px["diffPercentage"]}%** | {reg_str} | {"; ".join(notes) or "轻微样式/文案"} · [{pathlib.Path(p["diffPng"]).name}](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/{p["diffPng"]}) |')

(REPORTS_DIR / '01-PRD1-vs-PRD2-Full-Comparison.md').write_text('\n'.join(r1), encoding='utf-8')


# ==============================================================================
# REPORT 02: 02-Sanbao-Code-vs-PRD2-Strict-Audit.md
# ==============================================================================
r2 = []
r2.append('# 02 · Sanbao 源码对照 PRD2 严格像素与契约审计报告（主整改依据）\n')
r2.append(f'- **生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
r2.append('- **被审计代码真源**: `https://github.com/zjgulai/Sanbao` `upstream/main` @ Commit `6193a9939794da73eb613c97a9ee4b63d8d7b9da`（只读 `git archive` 离线导出至 `.audit/prd-code-diff/sanbao-upstream/`；本地工作区 `/Users/ll/Documents/Sage/Sanbao` 当前停留在 `feat/store-workflows`，审计期间**零改动**）')
r2.append('- **主验收原型真源**: Google Stitch Project `11167952065278097692`（PRD2，148 张定稿 App 屏）')
r2.append('- **双轨实跑覆盖**:')
r2.append(f'  1. **全量 148 屏独立无头渲染审计**（`dist/web-harness/` + 按屏隔离 Playwright Context，彻底避免 `window.name` 跨屏串写）：`readyOk = {csum["readyOkCount"]}/148`、`consoleErrors = {csum["consoleErrorsTotal"]}`、`pageErrors = {csum["pageErrorsTotal"]}`、`overflowX = {len(csum["overflowXScreens"])}`、`幽灵人名 = {len(csum["ghostScreens"])}`')
r2.append(f'  2. **真实 Electron 客户端实机探针（`dsh-app://app`，`app13` 套件）**：通过 `scripts/visual-fidelity/stitch-pilot.mjs --suite app13` 拉起真实 Electron + Host 运行时，13 屏实机抓图交叉核对：`8 passed` / `4 invalid`（共享壳层导致对照组 `alignmentRatio >= 0.90`）/ `1 failed`（`app13-experts`, `0.885 < 0.90`）\n')

r2.append('## 1. 总体完成度评分与覆盖率统计\n')
r2.append(f'- **画板接入与路由完备率**: **148 / 148 (100%)** PRD2 App 屏已全部接入 `web-harness/stitch-v2-screen-states.ts` 且可零报错渲染；`apps/sage-shell/src/shared/evo-contracts.ts` 旧路径残留 **0** 处，已收敛至 `apps/sage-shell/src/domain/evo-contracts.ts`。')
r2.append(f'- **全量 148 屏像素差异统计（Code vs PRD2）**: `min = {csum["minDiffPct"]}%` (`01`), `median = {csum["medianDiffPct"]}%`, `mean = {csum["meanDiffPct"]}%`, `max = {csum["maxDiffPct"]}%` (`A02b`)；同视口 67 屏中位数 `13.835%`，均值 `15.805%`。')
r2.append(f'- **差异分布区间**: `<5%` = **{csum["diffBuckets"]["lt5"]}** 屏， `5%–20%` = **{csum["diffBuckets"]["5to20"]}** 屏，`20%–40%` = **{csum["diffBuckets"]["20to40"]}** 屏，`>=40%` = **{csum["diffBuckets"]["ge40"]}** 屏（其中 15 屏为 400px 抽屉缺暗色遮罩层导致主画布像素差达 `74.7%–99.0%`，并非抽屉内部缺失）。')
r2.append('- **综合像素与契约成熟度评级**: **78 / 100**（骨架连通性、安全沙箱、无报错、`36×22px` 开关已高度对齐；主要扣分集中在：扩展域残余工程黑话与 `nexscope`、契约 Guard 旁路、`A08e`/`A08f` Fixture 与真实业务组件不完全一致、`.shell-topline` 顶栏架构与设置/抽屉遮罩差异、以及批量按钮高度与底栏不对称问题）。\n')

r2.append('## 2. 真实 Electron (`dsh-app://app`) `app13` 13 屏实机探针交叉校验\n')
r2.append('运行命令：`scripts/visual-fidelity/stitch-pilot.mjs --suite app13`，实机截屏与 PRD2 基线及 `dist/web-harness` 实跑截图对比如下：\n')
r2.append('| Electron Suite ID | 对应页面 / PRD2 Screen ID | `stitch-pilot` 判定 (`alignment` / `control`) | 实机 Electron vs PRD2 像素 diff% | 实机 Electron vs Harness diff% | 实机捕捉到的真实缺陷 |')
r2.append('| :--- | :--- | :--- | :--- | :--- | :--- |')
e_notes = {
    'app13-new-task-1440x900': '顶部提示卡 + Composer + 10类场景将「上午好」标题完全挤出首屏；左下角为 `用量` + `账 · 已登录`',
    'app13-search-1440x900': '全局搜索模态入口正常；Zone 0 为独立 `42px` 顶栏',
    'app13-workflow-1440x900': '底部工作流板块卡在 `正在连接云端 Store…` (`loading` spinner)',
    'app13-experts-1440x900': '实机 fail (`0.885`)；`枢衡` 卡片暴露 `Skills装配` 与 `Case Control` 黑话；首卡红框高亮；多 `全部 53` 行距偏差',
    'app13-knowledge-1440x900': '主体接近 PRD2；顶部 Zone 0 分栏线及左下角 `用量 / 账` 偏差',
    'app13-extensions-1440x900': '主机实机扩展激活数量膨胀（扩展包 211 / 技能 251 / 待重启 207），且直接显示 `dsh-plugin-seller-protocol`、`@deepseek-ai/dsh-experimental-translator`、`(active)`、`arm64 裁剪验证` 等内部工程黑话',
    'app13-inbox-1440x900': '实机处于空收件状态（vs Harness 预设待办），右上方多 `待办事项 / 消息与唤醒 / 渠道接入` Tab',
    'app13-artifacts-1440x900': '主体布局较贴近，差异集中在壳层顶栏/侧栏',
    'app13-automations-1440x900': '规则列表还原较稳；局部底栏与顶栏像素差',
    'app13-in-progress-1440x900': 'region alignment 1.00，像素差 7.674%（壳层顶栏/底栏）',
    'app13-workspace-1440x900': 'region alignment 1.00，与 Harness 仅差 0.883%',
    'app13-all-tasks-1440x900': 'region alignment 1.00，与实机已有会话行数量相关',
    'app13-settings-billing-1440x900': '路由映射至 `node_5121386754694372002` 却默认停在 `外观与显示 (68)`；实时预览区存在盒套盒实线边框且底部密度选择器略贴边',
}
for er in electron_rows:
    if er['id'] == 'control-app-newtask-1440x900':
        continue
    r2.append(f'| `{er["id"]}` | {er["appPage"]} / `{er["screenId"]}` | **{er["verdict"]}** (`{er["alignmentRatio"]}` / ctrl `{er["controlRatio"]}`) | **{er["candVsPrd2Pct"]}%** | **{er["candVsHarnessPct"]}%** | {e_notes.get(er["id"], "")} |')
r2.append('')

r2.append('## 3. PRD2 矩阵 `[待新增]` 22 项的仓库真实落点与结构状态对照\n')
r2.append('| PRD2 屏号 | PRD2 Matrix 标注路径 | Sanbao (`upstream/main`) 真实文件路径 | 状态判定 |')
r2.append('| :--- | :--- | :--- | :--- |')
for code, exp, act, st in matrix_pending_verified:
    r2.append(f'| **{code}** | `{exp}` | `{act}` | {st} |')
r2.append('')

r2.append('## 4. 严格分级缺陷清单（P0 / P1 / P2 · 均含全 6 要素）\n')

def add_issue(iid, sev, scr, loc, expected, actual, fix):
    r2.append(f'### {iid} · [{sev}]')
    r2.append(f'- **[问题编号]**: `{iid}`')
    r2.append(f'- **[对应 PRD2 Screen ID]**: `{scr}`')
    r2.append(f'- **[Sanbao 源码路径:行号]**: `{loc}`')
    r2.append(f'- **[PRD2 设计期望值]**: {expected}')
    r2.append(f'- **[代码实测值/像素偏差率]**: {actual}')
    r2.append(f'- **[最小化修复建议]**: {fix}\n')

r2.append('### 4.1 P0 · 阻断上线、红线泄露与功能残缺\n')

add_issue(
    'P0-01', 'P0', 'A14 / A16 / A16b / A17 / A18b / 27',
    'apps/sage-shell/src/product/plugin-inventory-projection.ts:118,127,143,319-320,365-366,411-412,484-485; apps/sage-shell/src/product/app/desktop/extensions/installed-plugins-section.tsx:269,272,279; apps/sage-shell/src/product/app/desktop/extensions/extension-items.tsx:45-48; apps/sage-shell/src/product/commerce/overseas-commerce-catalogs.ts:12,16,21,25; apps/sage-shell/src/product/app/desktop/extensions/mcp-preset-templates.ts:34,55,60,76,81,103; apps/sage-shell/src/product/app/desktop/extensions/mcp-form-v2.tsx:341; apps/sage-shell/src/product/expert-registry.generated.ts:32; apps/sage-shell/src/web-harness/harness-m61-autodrive.ts:175',
    'PRD2 C3/C8 口径严禁对卖家暴露任何内部包名、实验性内部协议、非官方第三方源（如 `nexscope` / `社区市场`）以及内部工程术语（`MCP`、`skill`、`GitHub`、`dsh-`、`Case Control`、`arm64`、`kb-agent-qa`、`NativeAgent`、`JSON 导入`）。',
    '真实 Electron `app13-extensions` (`candVsBase=14.017%`, `[热力图无单独/见实机 candidate-app13-extensions-1440x900.png]`) 与 `A16b` (`diff=85.723%, drawer=97.4%`, `[diffs/code-vs-prd2/node_15820989902671042435-diff.png]`)、`A17` (`diff=11.425%`, `[diffs/code-vs-prd2/node_12416808920130513237-diff.png]`)、`27` (`app13-experts failed ratio=0.885`) 中：**卡片直接明文渲染** `dsh-plugin-seller-protocol`、`@deepseek-ai/dsh-experimental-translator`、`(active)`、`arm64 裁剪验证`、`mcp:github / mcp:shopify_admin / mcp:amazon_sp_api / mcp:exa_search`、`社区市场 / 社区已安装`、`nexscope`、`NativeAgent知识库 / kb-agent-qa`、`JSON 导入`、`Skills装配`、`Case Control`。',
    '在投影层（`plugin-inventory-projection.ts`、`extension-items.tsx`、`mcp-preset-templates.ts`）与专家描述生成清单中屏蔽包 ID/协议前缀，仅展示中文能力标题与受信任官方来源标签；移除 `nexscope`/`社区市场` 残余，并将 `A16b` Harness 自动驱动目标切换至官方示例包。'
)

add_issue(
    'P0-02', 'P0', 'A08e',
    'apps/sage-shell/src/web-harness/harness-scenario-presets-h1.ts:175-220; apps/sage-shell/src/product/app/desktop/session/session-sentiment-workflow-card.tsx:23; apps/sage-shell/src/product/app/desktop/session/content-review-card.tsx:97-124',
    'PRD2 `A08e` 展示「用户情绪分析」完整三件标准交付产物（报告/明细CSV/编码表）、样本量三档结算 selector（`≥50` / `30–49` / `≤29` 100% 解冻）、5 位专家接力动作条，以及合规专家「律衡」未复核通过前实色禁用「复制草稿/导出文件」。',
    '`A08e` (`node_596384768125251580`, `diff=19.884%, main=22.83%`, `[diffs/code-vs-prd2/node_596384768125251580-diff.png]`) 实跑仅渲染单一 `ContentReviewCard` (`listings/de/pitch.md` 1 条高亮)；虽仓库已存在 `SessionSentimentWorkflowCard` 与 `complianceGate` 属性（仅被单测 `wave-h1-dto-and-surfaces.spec.ts:224` 消费），但 `a08e-compliance-gate` 场景与默认工作流流转中均未装配 `store-sentiment-session` 卡片及 `complianceGate`，页面「导出报告」保持可用态！',
    '在 `harness-scenario-presets-h1.ts` 与后端结果投递装配管线中为情绪分析交付同时注入 `store-sentiment-session` + `content-review` 的 `complianceGate: { reviewedByLvheng: false }`，让生产会话与验收画板 1:1 合流。'
)

add_issue(
    'P0-03', 'P0', 'A08f',
    'apps/sage-shell/src/web-harness/harness-scenario-presets-h1.ts:62-173; apps/sage-shell/src/product/app/desktop/session/DeterministicCalculatorCard.tsx:72',
    'PRD2 `A08f` 统一渲染 **4** 组跨境确定性核算器（1.毛利与保本 ROAS、2.头程材积重与阶梯运费、3.Listing 硬性合规尺寸阈值、4.1688 阶梯采购报价），附底部操作条（「生成完整利润表」「补充头程必填依据」）及右侧栏 `3/4 已核算` 参与进度。',
    '`A08f` (`node_3373369438450972353`, `diff=14.988%, main=15.96%`, `[diffs/code-vs-prd2/node_3373369438450972353-diff.png]`) 仅并排渲染 `2` 个核算器（毛利与合规尺寸），缺第 `2` 号头程材积重与第 `4` 号 1688 阶梯报价卡片，亦无底部 CTA 按钮区；且主标题显示开发期脚本名 `演示剧本 · a08f-calculators-pass-and-abstain`。',
    '补齐第 2/4 类核算卡展示与底部交互动作缝接线，对齐 4 卡纵向汇总结构并过滤 `演示剧本 ·` 脚本前缀。'
)

add_issue(
    'P0-04', 'P0', '70',
    'apps/sage-shell/src/product/app/desktop/ui/styles-v2-shell.ts:20; apps/sage-shell/src/product/app/desktop/settings/settings-models-pane.tsx:351-367',
    'PRD2 `70` 右上角动作与 Zone 0 状态舱互不遮挡，且顶部首屏呈现 3 张推理偏好路由卡（平衡路由 / 深度优先 / 极速省额）。',
    '实跑截图 `70` (`node_2668846073739404604`, `diff=9.913%`, `[diffs/code-vs-prd2/node_2668846073739404604-diff.png]`) 可直观看到：因 `.home-page:has(.settings-shell) > .shell-topline` 设 `position: absolute; top: 0; right: 0; z-index: 12;` 而未让位，**右上角绿色 `已就绪` 状态胶囊与铃铛物理重叠盖住了 `+ 添加模型` 黑色主按钮右上角**！且路由偏好卡被 `实例 API Key` 与 `Embedding` 挤到 `900px` 视口折线以下。',
    '彻底移除绝对定位叠压（将 Zone 0 纳入 `PageHeader` Flex 右侧流式槽位，或在 `.settings-pane` 顶部预留高度），并把 `RoutingSection` 上移至 `ModelsPane` 首位以对齐 PRD2 `70` 信息优先级。'
)

add_issue(
    'P0-05', 'P0', 'A17',
    'apps/sage-shell/src/product/app/desktop/styles-overhaul.ts:552',
    'PRD2 `A17` 连接器卡片底部操作栏按钮不溢出卡片边界、自动换行或收纳至详情抽屉。',
    '`A17` (`node_12416808920130513237`, `diff=11.425%`, `[diffs/code-vs-prd2/node_12416808920130513237-diff.png]`) 实跑中，`.extension-card .market-card-actions` 仅设 `display: flex; justify-content: space-between; gap: 8px;` 而**缺少 `flex-wrap: wrap`**，当 `飞书告警通道` 卡片同时放 4 个操作按钮（`查看详情 / 编辑配置 / 一键绑定知识库 / 立即重启 Sage`）时，第 4 个按钮直接冲破卡片右边框视觉溢出。',
    '在 `styles-overhaul.ts:552` 添加 `flex-wrap: wrap;` 并严格控制卡片底栏主/次操作不超过 2–3 个，长链路操作收敛进 400px 抽屉。'
)

add_issue(
    'P0-06', 'P0', '03',
    'apps/sage-shell/src/product/app/desktop/desktop-home-content.tsx:161-330; apps/sage-shell/src/product/app/desktop/ui/styles-v2-shell.ts:17',
    'PRD2 `03` 新建任务首屏居中展示品牌问候（「上午好 / 今天想先推进哪件跨境工作」）+ 简洁输入框 + 4 条「试试这些」建议卡，无遮挡与裁切。',
    '`03` (`node_7122358522196340610`, `diff=9.451%`, `[diffs/code-vs-prd2/node_7122358522196340610-diff.png]`) 及真实 Electron `app13-new-task` (`candVsBase=14.211%`) 中，由于同时堆叠未配置凭证引导卡 + Composer 内常驻 `即将随消息携带：知识范围：不使用知识库` 提示条 + 下方 `10 类经营场景` 双栏大网格，加上 `.home-page:has(.welcome-content.sg-home)` 为 `justify-content: center`，内容总高超过 `900px` 导致顶部的「上午好」问候标题被**整行顶出首屏上方不可见**。',
    '调整 `.home-page` 垂直对齐为 `justify-content: safe center` 或适度上收首屏板块间距，将 `10 类经营场景` 默认折叠为与「试试这些」等高的精选入口或独立「全部模板」抽屉（参考 PRD2 `03/04` 职责分工）。'
)

add_issue(
    'P0-07', 'P0', 'A01',
    'apps/sage-shell/src/product/app/desktop/extensions/store-workflow-section.tsx:597-600; apps/sage-shell/src/product/app/desktop/extensions/extensions-page.tsx',
    'PRD2 `A01` 首屏工作流列表与 Store 目录可独立就绪并诚实区分状态，不留死循环 loading 卡片。',
    '真实 Electron `app13-workflow-1440x900` (`verdict=invalid, candVsBase=16.974%`, `[live-electron/app13/candidate-app13-workflow-1440x900.png]`) 中，8 个本地工作流卡片下方直接露出一张高度截断的占位框，内部仅居中显示旋转 loading 图标（命中 `store-workflow-section.tsx:597` `probe === "loading"`）。且 `app13-settings-billing-1440x900` 在 Electron 路由激活后实际停留在 `外观与显示 (68)` 而非 `用量与账单 (A13)`。',
    '检查 Electron 实机 Store 探测超时熔断与 `settings-billing` 初始 `pane` 传参接线（确保 `app13-settings-billing` 默认挂载 `usage` 面板）。'
)

r2.append('### 4.2 P1 · 契约断点、状态真值分离、核心布局与壳层结构偏差\n')

add_issue(
    'P1-01', 'P1', 'A08c / A17 / 03',
    'apps/sage-shell/src/domain/evo-contracts.ts:24,231,273,278,376',
    'PRD2 工程规范要求桌面端核心页面 100% 消费 `domain/evo-contracts.ts` 定义的 8 组共享 DTO 与运行时守卫函数（禁组件层重写校验逻辑或自算 ROI）。',
    '静态全仓 AST/引用审计实测：`ConnectorInstanceDTO`（`product=0, appservice=0, main=0`）、`parseKnowledgeSelectionIntent`（`product=0`）、`BUSINESS_ACTION_INTENTS`（`product=0`）、`metricValue`（`product=0`）、`roasFromBackend`（`product=0`）均未在 `product/` 中直接消费；页面以本地 `DesktopMcpServer` 拼装代替完整 `ConnectorInstanceDTO`（仅保留了 `inferConnectorSystemCategory`）。',
    '在 `desktop/client` 与 `desktop/extensions`、`desktop/composer` 中直接复用 `evo-contracts.ts` 的类型和 Guard（`parseKnowledgeSelectionIntent`、`metricValue`、`ConnectorInstanceDTO`），确保编排与状态真值受编译期类型保护。'
)

add_issue(
    'P1-02', 'P1', 'A10a / A05b / A13 / 65 / DS1-A6*',
    'apps/sage-shell/src/product/app/desktop/session/session-rail-sections.tsx:245; apps/sage-shell/src/product/app/desktop/extensions/store-run-lifecycle-cards.tsx:142,154,283; apps/sage-shell/src/product/app/desktop/session/session-quote-card.tsx:174; apps/sage-shell/src/product/app/desktop/settings/usage-billing-page.tsx:510,513; apps/sage-shell/src/product/app/desktop/settings/topup-confirm-modal.tsx:67,78; apps/sage-shell/src/product/app/desktop/settings/billing-account-modals.tsx:448; apps/sage-shell/src/product/app/desktop/ui/sidebar-usage-entry.tsx:229',
    'PRD2 严格要求：13 个内部工程词（含 `requestId`）卖家可见正文清零；计费单位 `credits` 统一全小写。',
    '虽全仓可见运行态正则未扫到大写英文缩略词，但 `session-rail-sections.tsx:245` 在界面 `setNote` 显式拼接了原始 `requestId`（`已发到侧聊 ${sideChatId}（回执 ${outcome.requestId}）。`）；且全仓 `product/` 共有 **10** 处 UI 文本误将 `credits` 首字母大写为 `Credits`。',
    '移除 `session-rail-sections.tsx:245` 的 `${outcome.requestId}`（仅写入 `data-reason` 或脱敏诊断）；批量替换 10 处 `Credits` 为小写 `credits`。'
)

add_issue(
    'P1-03', 'P1', '03 / 15 / 15b / 27 / 39 / 48 / 54 / A01 / A14 / A15 / A17',
    'apps/sage-shell/src/product/app/desktop/page.tsx:486; apps/sage-shell/src/product/app/desktop/ui/page-header.tsx:1-78; apps/sage-shell/src/product/app/desktop/ui/styles-v2-shell.ts:15',
    'PRD2 规定 11 个核心一级列表页不另立固定高度整行顶栏，而是将 Zone 0 轻量状态舱（绿点 + `已就绪` 胶囊 + 通知铃铛）内联摆放在各页 `PageHeader` 右上角与标题同一水平基线（`zone0InlinePageHeader`）。',
    '实跑统计：全仓 **`zone0InlinePageHeaderCount = 0`**，**`zone0ToplineBarCount = 93`**！代码统一在 `<main>` 上方插入独立 `42px` `.shell-topline` 整行顶栏（仅会话页内联至 `.session-header-zone0`），把主画布整体下压 `42px`，是所有一级列表页出现 `8%–16%` 系统性纵向位移与像素偏差（`header_zone0 diff`）的第一结构根因。',
    '改造 `PageHeader` 组件增加标准 `zone0Slot`，取消非会话/非欢迎页顶部整行 `42px .shell-topline`，仅在无 `PageHeader` 的异常整板页保留右上角浮置态。'
)

add_issue(
    'P1-04', 'P1', 'A01c / A02 / A02b / A02c / A03 / A04 / A16 / A16b / A18 / A20c / A21 / A21b / 45 / 48b / DS1-A3 / DS1-A4',
    'apps/sage-shell/src/product/app/desktop/extensions/styles-plugin-drawer.ts; apps/sage-shell/src/product/app/desktop/ui/styles-v2-shell.ts; apps/sage-shell/src/product/app/desktop/extensions/access-plan-pairing-drawer.tsx',
    'PRD2 对所有 `400px` 详情抽屉与 `DS1` 引导确认弹窗均定义了统一的背景遮罩压暗状态对比度（抽屉：`186,184,179` 暗侧栏 / `195,195,195` 暗主区；弹窗 `DS1-A3/A4`：`248,247,243`）。且 `A20c` 应包含本地复用 vs 新增五类归口对照、四态分项回执、七维门禁 `5/7`。',
    '15 张 `400px` 抽屉屏代码未渲染背景暗色 scrim，直接导致全图像素 diff 高达 **`74.666%–98.994%`**（其中 `sidebar` 与 `main` 占 `98.6%–100%` 像素改变，而抽屉本体仅差 `10.35%–33.41%`）；反向地，`DS1-A3` (`82.768%`)、`DS1-A4` (`81.96%`) 代码加暗了遮罩而 PRD2 未暗化。同时 `A20c` (`diff=81.184%, drawer=33.41%`) 缺失 PRD2 的「执行后分项四态回执」与「七维门禁条」，且主区 `搜索名称/说明/标签` 输入框被 `400px` 抽屉裁切截断。',
    '在抽屉容器层统一决策是否启用轻量 `scrim`（若对齐 PRD2 抽屉规范，则添加 `backdrop/scrim` 并修正抽屉开启时主栏弹性宽度避免裁切 `A20c` 搜索框）；补全 `A20c` 四态回执与七维门禁视图。'
)

add_issue(
    'P1-05', 'P1', '32 / 32b / 55b / A18b',
    'apps/sage-shell/src/product/app/desktop/experts/new-expert-wizard-page.tsx:45-100; apps/sage-shell/src/product/app/desktop/extensions/mcp-form-v2.tsx; apps/sage-shell/src/product/app/desktop/windows/excel-diff-panel.tsx',
    'PRD2 中 `32/32b`（新建专家向导）与 `A18b`（添加连接器）均为压暗主画布之上的居中模态弹窗；`55b` 为带模糊遮罩的模态/隔离审查窗。',
    '实跑 `32` (`diff=59.453%`)、`32b` (`diff=48.072%`)、`55b` (`diff=72.059%`)、`A18b` (`modal.h=988px > 900px`, `diff=13.165%`) 在形态上均发生偏航：`32/32b` 变为整页内嵌双栏页面且右侧预览标题 `扩展能/力` 折行；`A18b` 在扩展管理列表下方内联展开超长表单（高 `988px` 突破视口且含 `239px` 宽预设卡换行到 `86px` 高）；`55b` 在代码里以无侧栏独立 Window 视图呈现。',
    '将 `32/32b` 和 `A18b` 包装为受控居中 `Dialog` 模态容器（`max-h-[820px]` 内部滚动），与 PRD2 交互弹窗规范统一。'
)

add_issue(
    'P1-06', 'P1', '79 / 80 / 81 / 68 / A13 / 全量设置页 (20 屏)',
    'apps/sage-shell/src/product/app/desktop/settings/enterprise-governance-views.tsx:1-168; apps/sage-shell/src/product/app/desktop/settings/settings-view.tsx:141-168',
    'PRD2 规定 20 个设置页采用干净的 `210px` 12 项扁平 `<nav aria-label="设置导航">`；`79/80` 虽有「云端统一治理」横幅，但页面仍展示已同步管理员摘要/4 张 KPI 磁贴与 4 行域名配额明细参考表。',
    '设置页实跑（`68 diff=13.92%`, `A13 diff=16.55%`, `79 diff=12.001%`, `80 diff=11.387%`, `81 diff=14.507%`）显示：1）`settings-view.tsx:144-160` 额外增加了 `返回应用` 按钮、`搜索设置...` 输入框及 3 个分组大标题，导致 12 项列表纵向下移；2）Wave M4 (`enterprise-governance-views.tsx`) 把 `79/80` 的 4 张指标磁贴与组织域席位表裁减为单个极简卡片+跳转按钮。',
    '按双原型融合评审结论明确设置侧栏是否保留搜索框与返回钮；如对齐 PRD2 `text-4f021e3e.txt` 口径，`79/80` 可保持诚实只读边界但建议恢复组织共享池 4 项统计卡片。'
)

add_issue(
    'P1-07', 'P1', '全量 143 屏带侧栏页面 (03 / 48 / A13 / 15 / 16 等)',
    'apps/sage-shell/src/product/app/desktop/desktop-sidebar-shell.tsx:520-524; apps/sage-shell/src/product/app/desktop/ui/sidebar-account-entry.tsx:183-188; apps/sage-shell/src/product/app/desktop/styles-lifecycle.ts',
    'PRD2 规范：左栏导航仅 10 项核心入口（无单独 `用量` 行），左下角为 `李 · 账号与设置 · 本期已用 1,180 credits` 的 `<button aria-haspopup="menu">`，收件/进行中角标为 `6`/`9`（或实心红胶囊），工作区无违规红色左竖线。',
    '全量 **143 / 143** 屏带侧栏实测：1）左栏多了第 11 项 `用量`（`desktop-sidebar-shell.tsx:521`）；2）左下角 `AccountEntry` 在 143 屏全部渲染为头像首字 **`账`**（`143/143`）、文案 **`已登录`**（仅 `A13` 显示 `已登录 · 本期 5,400`）且属性为 **`aria-haspopup="dialog"`**（`143/143`）；3）工作区增加 `置顶/全部` 分组并在收件/工作区置顶行出现左侧红点/红边框标识。',
    '修复 `sidebar-account-entry.tsx:183-188`：改为 `aria-haspopup="menu"`，头像首字从当前用户名动态取首字（Fallback `李`/`L`），副文案统一绑定本期实时 `1,180 credits`（或对齐 `UsageEntry` 收纳策略）。'
)

r2.append('### 4.3 P2 · 像素级工艺、按钮高度、对称边距、颜色与 `tabular-nums` 偏差\n')

add_issue(
    'P2-01', 'P2', '70 / 71 / 78 / A18b / A02 / A20c / 25 / 25b 等 74 屏',
    'apps/sage-shell/src/product/app/desktop/styles-shell.ts:221; apps/sage-shell/src/product/app/desktop/ui/styles-craft.ts:16',
    'PRD2 与工艺红线要求页头主按钮 `36px`、常规按钮 `32px`、输入框胶囊 `28px`，单行文字按钮禁折行且不得被 `text-box: trim-both` 压扁至 `<=23px`。',
    '全量 148 屏 `5,806` 个 `<button>` 实测：虽大按钮高度整体表现优于 PRD2 静态画板，但仍检出 **`103` 个 `<=23px` 压扁按钮**（分布在 70 屏：`session-title-edit` 标题按钮 `h=19px`、`.sage-suggestion-chip` `h=19px`、`A20c` 市场子 Tab `h=23px`、`A02/98-E1` 步骤内开关 `h=23px`）与 **`9` 个高 >42px 折行按钮**（集中于 4 屏：`70` 路由选择卡 `h=106, w=258`、`71` **`添加记忆` 折成两行 `h=52, w=73`**、`78` Beta 卡片 `h=100, w=272`、`A18b` 预设卡 `h=86, w=239`）。',
    '给 `71` 「添加记忆」按钮补充 `white-space: nowrap;` 与标准 `32px (h-8)`；为 `.session-title-edit`、`.sage-suggestion-chip`、市场子 Tab 移除 `text-box: trim-both` 并补齐 `min-height: 28px/32px`。'
)

add_issue(
    'P2-02', 'P2', '全量 148 屏（含 03b / 04 / A01 / A02 / 68 / A16 等）',
    'apps/sage-shell/src/product/app/desktop/styles-shell.ts; apps/sage-shell/src/product/app/desktop/styles-overhaul.ts:552',
    '卡片/弹窗/输入框 `border-t` 分隔底栏的 `padding-top` 与外层容器底部 `padding-bottom` 保持严格 1:1 视觉对称。',
    '148 屏共检测 `1,203` 个带 `border-top` 的操作/底栏容器，仅 **`14` 个满足严格 `pt === parentPb` 对称**（`1.2%`），其余 **1,189** 处存在偏差（如 `03b` `.sg-credential-guide-footer` `pt=12` vs 外层 `pb=20`；`04` `.task-template-foot` `pt=10` vs 外层 `pb=16`）。',
    '按外层容器 `pb` (`12px / 16px / 24px`) 统一标准化 `.market-card-actions`、`.task-template-foot`、`.sg-modal-footer` 的 `padding-top`。'
)

add_issue(
    'P2-03', 'P2', '23 / A08e / A11 / A12 / 39 / 41 / 42 / A13 / 全仓 CSS',
    'apps/sage-shell/src/product/app/desktop/ui/styles-v2-foundation.ts:147,148,159,172; apps/sage-shell/src/product/app/desktop/styles-overhaul.ts:527; apps/sage-shell/src/product/app/desktop/session/styles-session.ts:152,176; apps/sage-shell/src/product/app/desktop/ui/styles-craft.ts:92,96; apps/sage-shell/src/product/app/desktop/ui/styles-static-surface.ts:80',
    '降噪工艺红线：禁在语义/禁用/失效状态使用 `opacity-*`（须用实色令牌 `disabled`/`disabled-text`/`surface-muted`）；禁「卡片套卡片」实线边框嵌套（Zero Box-in-Box）；单区域禁出现多个 `primary-button`。',
    '静态扫描在样式表检出 **12** 处 `opacity < 1.0` 规则（如 `styles-v2-foundation.ts:159` `.kg-node-superseded { opacity: .45; }`、`styles-overhaul.ts:527` `.review-finding-applied { opacity: 0.72; }`、`styles-craft.ts:96` `[data-pending="true"] { opacity: 0.72; }`）；实跑在 `68` 实时效果预览框 (`styles-shell.ts:341-354`)、`48` 右侧审批卡 (`styles-ui.ts:155 + styles-static-surface.ts:202`)、`A20c` 抽屉归口分组框 (`styles-plugin-drawer.ts:38`) 存在**实线套娃边框**；`enterprise-governance-views.tsx` 与 `access-plan-pairing-drawer.tsx`、`inbox-decision-workbench.tsx` 单文件出现多 `primary-button`。',
    '将 11 处状态类 `opacity` 替换为 `--sage-surface-muted` / `--sage-disabled-text`；盒套盒改为 `--sage-raised` 无边框底色或 `--sage-divider-hairline` 发丝线。'
)

add_issue(
    'P2-04', 'P2', '03 / 03c / T01–T09 / 68',
    'apps/sage-shell/src/product/theme-tokens.ts:115,290; raw/prd2/files/sage-craft.css:29,151',
    'PRD2 `sage-craft.css` 中 `:root` (`fashion-editorial`) 声明 `--sage-radius: 14px`，而 `sage` 主题声明 `--sage-radius: 10px`。',
    '代码中 `theme-tokens.ts:115,290` 为 `fashion-editorial = 10px`, `sage = 14px`（与 **PRD1** 完全一致！而在 `68` 设置页文案中亦写为「时尚·编辑 · 圆角 10px」与「标准·稳重 · 圆角 14px」），形成代码/PRD1 vs 线上 PRD2 CSS 的 4px 圆角逆转。',
    '该项属于 PRD2 CSS 倒置失误（Electron 与 PRD1 自洽），**建议保持代码 `10px / 14px` 不动，直接反改 PRD2 `sage-craft.css` 与线上画板对齐**。'
)

r2.append('## 5. PRD2 全量 148 画板 ↔ Sanbao 真实源码/Harness 1:1 映射与逐屏审计总表\n')
r2.append('| # | Screen ID | 标题 (`PRD2 ID`) | Layer | 真实代码/Harness 落点 (`scenario` · 组件/路由) | 视口 (PRD2 / Code) | `diff %` | 侧栏/顶栏/主区/抽屉% | Zone0/压扁/折行/对称 | 热力图 |')
r2.append('| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |')
PAGE_COMPONENT_MAP = {
    '新任务': 'desktop-home-content.tsx / session-view.tsx',
    '搜索': 'monitor-and-search-pages.tsx (SearchPage)',
    '工作流': 'extensions-page.tsx / workflows-pane.tsx',
    '进行中': 'workspace-and-matter-pages.tsx (MatterSection)',
    '全部任务': 'workspace-and-matter-pages.tsx (AllTasks)',
    '收件': 'inbox-decision-workbench.tsx',
    '通知中心': 'notification-center-page.tsx',
    '成果': 'workspace-and-matter-pages.tsx (Deliverables)',
    '专家': 'experts.tsx / new-expert-wizard-page.tsx',
    '知识中心': 'knowledge-ownership-view.tsx / external-kb-scope-edit.tsx',
    '扩展': 'extensions-page.tsx / access-plan-pairing-drawer.tsx',
    '自动化': 'automation-form.tsx / deliverable-to-automation-modal.tsx',
    '工作区': 'workspace-and-matter-pages.tsx / undo-writeback-stack.tsx',
    '账号与设置': 'settings-view.tsx / usage-billing-page.tsx / enterprise-governance-views.tsx',
    '用量与账单': 'settings-view.tsx (usage) / usage-billing-page.tsx',
}
for idx, sc in enumerate(sorted(cscreens, key=lambda x: (-x['diff']['diffPct'], x['code'])), 1):
    d = sc['diff']
    dom = sc['domSummary']
    rg = d.get('regions', {})
    z0_txt = 'inlineHdr' if dom['zone0']['statusInPageHeader'] else ('top42' if dom['zone0']['hasToplineBar'] else 'session/none')
    fc_tot = len(dom['footerChecks'])
    fc_sym = sum(1 for f in dom['footerChecks'] if f.get('symmetric'))
    bb = dom['btnBuckets']
    hm_path = f'file:///Users/ll/Documents/Sage/.audit/prd-code-diff/diffs/code-vs-prd2/{sc["screenId"]}-diff.png'
    m3_row = m3a_by_sid.get(sc['screenId'], {})
    wiring = ', '.join(m3_row.get('wiring', [])) or PAGE_COMPONENT_MAP.get(sc['appPage'], 'page.tsx')
    r2.append(
        f'| {idx} | `{sc["code"]}` | {esc_md(sc["label"])} (`{sc["screenId"]}`) | {layer_of(sc["code"])} | '
        f'`{sc["scenario"]}` · {esc_md(wiring)} | '
        f'{d["prd2Size"]} / {d["codeSize"]} | **{d["diffPct"]}%** | '
        f'{rg.get("sidebar","-")}%/{rg.get("header_zone0","-")}%/{rg.get("main","-")}%/{rg.get("drawer_400","-")}% | '
        f'{z0_txt}/`{bb["flat"]}`/`{bb["wrapped"]}`/`{fc_sym}/{fc_tot}` | '
        f'[{sc["screenId"]}-diff.png]({hm_path}) |'
    )

(REPORTS_DIR / '02-Sanbao-Code-vs-PRD2-Strict-Audit.md').write_text('\n'.join(r2), encoding='utf-8')


# ==============================================================================
# REPORT 03: 03-Code-to-PRD1-Delta-Assessment.md
# ==============================================================================
r3 = []
r3.append('# 03 · Code 向 PRD1 对齐与双版原型合入增量影响评估\n')
r3.append(f'- **生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
r3.append('- **评估目标**: 当产品/设计团队最终拍板融合 **PRD1（UI 精修 + 9 屏补充状态）** 与 **PRD2（Wave 8 架构 + `A08f`/`A20c` + 53 专家规范）** 时，评估当前基于 PRD2 编写的 `Sanbao` (`upstream/main 6193a993`) 代码的复用率、全局收敛杠杆与新增工作量。\n')

r3.append('## 1. 可零成本直接复用模块（现状代码已天然契合 PRD1 或双版共同优势）\n')
r3.append('| 模块 / 能力 | Sanbao 现状代码资产 | 与 PRD1 / PRD2 的融合评估 |')
r3.append('| :--- | :--- | :--- |')
r3.append('| **主题与圆角体系** | `product/theme-tokens.ts:115,290` (`fashion-editorial = 10px`, `sage = 14px`) + `46` 键完整三元Token | **100% 无需改动**！代码早已与 PRD1 正确的圆角方向一致（只需将 PRD2 的 `sage-craft.css` 修正对齐） |')
r3.append('| **开关控件 `role="switch"`** | 全量 30 处开关统一为 `36×22px (b=1px)` | **100% 复用**！已与 PRD1 的 `40/40` `36×22px` 标本一致 |')
r3.append('| **53 席专家标准目录 & 禁用词安全护栏** | `expert-registry.generated.ts` + `sanitizeDisplayDataRoot` | **保留 PRD2 / 代码现状**，无需退回 PRD1 的「林溪」或 `/Users/` 路径 |')
r3.append('| **148 屏状态契约底座 & 计算器算子** | `domain/evo-contracts.ts` + `DeterministicCalculatorCard.tsx` + `access-plan-pairing-drawer.tsx` | **直接继承** PRD2 + 代码已有架构，反哺合并进 PRD1 工程总表 |\n')

r3.append('## 2. 全局单点收口组件清单（改动 `<=5` 个共享文件即可抹平数百处跨页像素差异）\n')
r3.append('| 全局组件 / 样式收口点 | 目标文件 | 一次改动影响的画板范围 | 预计降低全仓像素差与工时 |')
r3.append('| :--- | :--- | :--- | :--- |')
r3.append('| **1. `PageHeader` 内联 Zone 0 状态舱** | `desktop/ui/page-header.tsx` + `desktop/page.tsx:486` + `styles-v2-shell.ts:15-20` | 取消非欢迎页固定 `42px .shell-topline`，内联至 11 核心列表页 Header 右侧 & 消除 `70` 按钮遮挡 | 覆盖 **93+** 屏，直接消除 `42px` 纵向系统错位（主区 `diffPct` 预计降 **4–8%**） · **0.5 天** |')
r3.append('| **2. 侧栏 `AccountEntry` & `UsageEntry` 收口** | `desktop/ui/sidebar-account-entry.tsx:183-188` + `desktop/desktop-sidebar-shell.tsx:520-524` | 将 `aria-haspopup="dialog"` 改回 `"menu"`；按定稿统一头像（`L`/`李`）与文案（`账户与设置`/`账号与设置` + `本期已用 1,180 credits`）；决定是否将 `UsageEntry` 折叠进账户菜单 | 覆盖 **143** 屏左下角区域（侧栏 `diff` 从 `10–14%` 降至 **<2%**） · **0.5 天** |')
r3.append('| **3. 按钮 `h-8/h-9/h-7` 与 `text-box` 作用域收敛** | `desktop/styles-shell.ts:221` + `desktop/ui/styles-craft.ts:16` | 移除 `.sg-suggestion-chip`、`.session-title-edit`、子 Tab 与小操作按钮上的 `text-box: trim-both`，补充 `min-height: 28/32/36px` 与 `white-space: nowrap` | 一次性修复全仓 **103** 个压扁按钮 + `71` 「添加记忆」等 **9** 个折行按钮 · **0.5 天** |')
r3.append('| **4. 全仓 `border-t` Footer 1:1 对称规则与套娃清理** | `styles-overhaul.ts:552` + `styles-shell.ts` + `styles-v2-foundation.ts` | 将 `.market-card-actions` 补 `flex-wrap: wrap` 并对齐上下对称边距；替换 `11` 处状态 `opacity` 为实色令牌；拆除 `appearance-preview-stage` / `inbox-decision-pane` 实线套娃边框 | 修复 `A17` 按钮溢出 + 改善 `1,189` 处底栏对称 + 清零工艺红线 · **1.0 天** |')
r3.append('| **5. 400px 抽屉与弹窗 Scrim 统一** | `desktop/styles-overhaul.ts` + `styles-plugin-drawer.ts` + `styles-v2-shell.ts` | 为 `400px` 右侧抽屉补统一轻遮罩并保持 `<main>` 宽度自适应，同时将 `32/32b`、`A18b` 转回受控居中模态框 | 一次解决 **15** 张抽屉屏 `75%–99%` 背景差与 `A20c` 搜索框裁切 + `32/32b/A18b` 形态偏差 · **1.5 天** |\n')

r3.append('## 3. 若吸纳 `Only_in_PRD1`（9 屏）所需新增页面、状态机与 DTO 清单\n')
r3.append('| PRD1 独有 Screen ID | 拟新增/扩展的前端模块落点 | 新增状态机 / 交互流 | 后端 / `evo-contracts.ts` DTO 增量 | 预估工作量 |')
r3.append('| :--- | :--- | :--- | :--- | :--- |')
r3.append('| **`A13b` 用量明细与退款记录** | `settings/usage-billing-details-pane.tsx`（由 `A13` 二级钻取进入） | 明细流水筛选（扣费 / 退款 / 冻结）、逐笔关联任务跳链、`导出明细 CSV` | 需后端分页账单流水 DTO (`UsageLedgerEntryDTO`: `entryId`, `kind: charge \| refund \| hold`, `creditsDelta`, `matterRef`, `refundReason`) | **2 天**（含后端/Mock 对接） |')
r3.append('| **`DS3-A05d` 报价过期与重报价** | `extensions/store-run-lifecycle-cards.tsx` 扩展过期分支 | 30 分钟报价倒计时失效态、`报价已过期` 标签、保留原参数与选择账户一键重新生成报价 | `StoreQuoteRead` 增加 `expiresAt` 与 `expired` 状态枚举 | **0.5 天** |')
r3.append('| **`DS3-A05e` 充值到账后继续运行** | `extensions/store-run-lifecycle-cards.tsx` + `topup-confirm-modal.tsx` | 官网充值回调唤醒/轮询刷新可用余额 -> 从「余额不足阻塞态」自动转为「可继续运行」按钮 | 现有 `billingAccounts` 轮询/回调事件复用 | **0.5 天** |')
r3.append('| **`DS3-A07f` 运行失败与一键重试** | `extensions/store-run-lifecycle-cards.tsx` 扩展 `failed` 态 | 明确展示「失败未扣费 / 已解冻预留 X credits」+ 原参数一键重试 | 现有 `StoreRunRead` 状态延伸 | **0.5 天** |')
r3.append('| **`DS3-A08f` 部分交付与按合格计费** | `session/session-sentiment-workflow-card.tsx` / `store-run-lifecycle-cards.tsx` | `2/5` 部分成功进度胶囊 + 扣费拆账（仅按合格份数计费、退回差额说明） | 需 `PartialDeliverySettlementDTO` (`submittedCount`, `deliveredCount`, `chargedCredits`, `refundedCredits`) | **1 天** |')
r3.append('| **`DS3-A10c` 申诉判定结果（成立/不成立）** | `session/session-appeal-status-card.tsx` | 双分支终态卡（成立：已全额退还 X credits；不成立：附核验依据说明） | `AppealReadDTO` 增加 `verdict: upheld \| rejected` 与 `verdictDetail` | **0.5 天** |')
r3.append('| **`DS2-A10d` 申诉补充材料弹窗** | `session/appeal-supplement-modal.tsx` | 申诉中状态（`A10b`）二次打开弹窗追加截图/文本说明并附在原申诉编号下 | 申诉补充提交接口 `appendAppealEvidence(appealId, files, note)` | **0.5 天** |')
r3.append('| **`S2-24` & `DS2-Cards`** | `web-harness/harness-m61-surfaces.tsx` + `ui/styles-wave-h2.ts` | 纯开发与视觉回归参考标本板（按钮锁态/骨架屏 + 会话卡片 8 态矩阵），不增加生产路由，仅同步纳入回归矩阵 | 无需后端 DTO | **0.5 天** |\n')

r3.append('## 4. 总结：建议的合入顺序（3 个 Sprint Wave）\n')
r3.append('1. **Step 1 · 先清红线与真值（1.5 天）**：清零扩展区 `dsh-plugin`/`nexscope`/`mcp:*`/`社区市场`/`Skills装配`/`requestId`/`Credits` 等卖家禁止术语；修 `A17` 底栏换行溢出；接入 `evo-contracts.ts` 未消费守卫；修复 Electron `app13-settings-billing` 初始路由与 `StoreWorkflowSection` 加载态死锁；补全 `A08e`/`A08f` 真实交付卡片。')
r3.append('2. **Step 2 · 全局壳层与工艺收口（3.0 天）**：`PageHeader` 内联 Zone 0（同步消灭 `70` 按钮遮挡与 `03` 欢迎页被顶出）；`AccountEntry` 语义与头像/用量统一；按钮 `h-8/h-9/h-7` 收敛及 `103` 扁钮/`9` 折行按钮修复；抽屉 scrim 与 `32/32b/A18b` 模态回归；替换 11 处 `opacity` 为实色令牌与拆除 `68`/`48` 套娃边框。')
r3.append('3. **Step 3 · 双版增量对齐与文档闭环（3.5 天）**：按 P0/P1 DTO 增补 PRD1 独有 `A13b` 账单流水+退款、报价过期/充值续跑/部分交付/申诉判定（`DS3-*`/`DS2-A10d`）；同步修订 Stitch PRD1/PRD2 工程文档至统一的 **155–160 屏全量口径**，最终达成「单一设计真源 ↔ 代码 1:1 像素与契约闭环」。\n')

(REPORTS_DIR / '03-Code-to-PRD1-Delta-Assessment.md').write_text('\n'.join(r3), encoding='utf-8')


# ==============================================================================
# DELIVERABLE 4: visual-diff-viewer.html
# ==============================================================================
viewer_records = []

# 1. Main 158 PRD2 screens (merged with PRD1 match & Code live render & diff)
p12_pairs_by_p2id = {p['prd2Id']: p for p in pairs}
only2_sids = {x['id']: x for x in align['onlyInPrd2']}

for m in m3a['screens']:
    sid = m['screenId']
    code = m['code']
    c_row = c_by_sid.get(sid)
    p12_row = p12_pairs_by_p2id.get(sid)
    prd1_id = p12_row['prd1Id'] if p12_row else None
    prd1_img = f'../renders/prd1/{prd1_id}.png' if prd1_id and (ROOT / f'renders/prd1/{prd1_id}.png').exists() else None
    prd2_img = f'../renders/prd2/{sid}.png' if (ROOT / f'renders/prd2/{sid}.png').exists() else None
    code_img = f'../renders/code/{sid}.png' if (ROOT / f'renders/code/{sid}.png').exists() else None
    hm_c2_img = f'../diffs/code-vs-prd2/{sid}-diff.png' if (ROOT / f'diffs/code-vs-prd2/{sid}-diff.png').exists() else None
    hm_p12_img = f'../{p12_row["diffPng"]}' if p12_row and (ROOT / p12_row['diffPng']).exists() else None

    c_diff_pct = c_row['diff']['diffPct'] if c_row else None
    p12_diff_pct = p12_row['pixel']['diffPercentage'] if p12_row else None
    dom_sum = c_row['domSummary'] if c_row else {}
    bb = dom_sum.get('btnBuckets', {})
    z0 = dom_sum.get('zone0', {})

    viewer_records.append({
        'kind': 'only_prd2' if sid in only2_sids else 'matched_app',
        'code': code,
        'screenId': sid,
        'prd1Id': prd1_id,
        'title': m['label'],
        'layer': layer_of(code, m['label']),
        'appPage': m['appPage'],
        'scenario': m['scenario'],
        'viewport': m['viewport'],
        'prd2Size': c_row['diff']['prd2Size'] if c_row else (p12_row['pixel']['prd2Size'] if p12_row else m['viewport']),
        'prd1Size': p12_row['pixel']['prd1Size'] if p12_row else None,
        'codeVsPrd2Pct': c_diff_pct,
        'prd1VsPrd2Pct': p12_diff_pct,
        'codeRegions': c_row['diff'].get('regions', {}) if c_row else {},
        'p12Regions': p12_row['pixel'].get('regions', {}) if p12_row else {},
        'hasDrawer': bool(dom_sum.get('drawer')),
        'hasModal': bool(dom_sum.get('modal')),
        'flatBtns': bb.get('flat', 0),
        'wrappedBtns': bb.get('wrapped', 0),
        'zone0': 'inline' if z0.get('statusInPageHeader') else ('bar42' if z0.get('hasToplineBar') else 'none/session'),
        'account': dom_sum.get('sidebar', {}).get('accountEntry') if dom_sum.get('sidebar') else None,
        'cssRadius': dom_sum.get('cssRadiusVar'),
        'prd1Img': prd1_img,
        'prd2Img': prd2_img,
        'codeImg': code_img,
        'hmC2Img': hm_c2_img,
        'hmP12Img': hm_p12_img,
    })

# 2. Add Layer 8 Only_in_PRD2 web screens (5 screens)
for x in align['onlyInPrd2']:
    sid = x['id']
    if sid in c_by_sid or sid in m3a_by_sid:
        continue
    viewer_records.append({
        'kind': 'only_prd2',
        'code': x['code'],
        'screenId': sid,
        'prd1Id': None,
        'title': x['title'],
        'layer': layer_of(x['code'], x['title']),
        'appPage': 'Web归档',
        'scenario': '',
        'viewport': x['viewport'],
        'prd2Size': x['viewport'],
        'prd1Size': None,
        'codeVsPrd2Pct': None,
        'prd1VsPrd2Pct': None,
        'codeRegions': {},
        'p12Regions': {},
        'hasDrawer': False,
        'hasModal': False,
        'flatBtns': 0,
        'wrappedBtns': 0,
        'zone0': 'web',
        'account': None,
        'cssRadius': None,
        'prd1Img': None,
        'prd2Img': f'../renders/prd2/{sid}.png' if (ROOT / f'renders/prd2/{sid}.png').exists() else f'../raw/prd2/screens/{sid}.png',
        'codeImg': None,
        'hmC2Img': None,
        'hmP12Img': None,
    })

# 3. Add 5 matched Layer 0 specification & prototype screens present in p12 pairs
for p in pairs:
    sid = p['prd2Id']
    if sid not in m3a_by_sid:
        viewer_records.append({
            'kind': 'matched_spec',
            'code': p['matchKey'],
            'screenId': sid,
            'prd1Id': p['prd1Id'],
            'title': p['prd2Title'],
            'layer': 'Layer 0 · 规范与原型',
            'appPage': '规范与原型',
            'scenario': '',
            'viewport': p['pixel']['prd2Size'],
            'prd2Size': p['pixel']['prd2Size'],
            'prd1Size': p['pixel']['prd1Size'],
            'codeVsPrd2Pct': None,
            'prd1VsPrd2Pct': p['pixel']['diffPercentage'],
            'codeRegions': {},
            'p12Regions': p['pixel'].get('regions', {}),
            'hasDrawer': False,
            'hasModal': False,
            'flatBtns': 0,
            'wrappedBtns': 0,
            'zone0': 'web',
            'account': None,
            'cssRadius': None,
            'prd1Img': f'../renders/prd1/{p["prd1Id"]}.png' if (ROOT / f'renders/prd1/{p["prd1Id"]}.png').exists() else None,
            'prd2Img': f'../renders/prd2/{sid}.png' if (ROOT / f'renders/prd2/{sid}.png').exists() else None,
            'codeImg': None,
            'hmC2Img': None,
            'hmP12Img': f'../{p["diffPng"]}' if (ROOT / p['diffPng']).exists() else None,
        })

# 4. Add Only_in_PRD1 (9 screens)
for x in align['onlyInPrd1']:
    sid = x['id']
    viewer_records.append({
        'kind': 'only_prd1',
        'code': x['code'],
        'screenId': sid,
        'prd1Id': sid,
        'title': x['title'],
        'layer': layer_of(x['code'], x['title']),
        'appPage': '仅 PRD1',
        'scenario': '',
        'viewport': x['viewport'],
        'prd2Size': None,
        'prd1Size': x['viewport'],
        'codeVsPrd2Pct': None,
        'prd1VsPrd2Pct': None,
        'codeRegions': {},
        'p12Regions': {},
        'hasDrawer': False,
        'hasModal': False,
        'flatBtns': 0,
        'wrappedBtns': 0,
        'zone0': 'prd1-only',
        'account': None,
        'cssRadius': None,
        'prd1Img': f'../renders/prd1/{sid}.png' if (ROOT / f'renders/prd1/{sid}.png').exists() else f'../raw/prd1/screens/{sid}.png',
        'prd2Img': None,
        'codeImg': None,
        'hmC2Img': None,
        'hmP12Img': None,
    })

viewer_payload = {
    'summary': {
        'prd1Total': align['counts']['prd1Total'],
        'prd2Total': align['counts']['prd2Total'],
        'exactMatched': align['counts']['exactMatched'],
        'onlyPrd1': align['counts']['onlyInPrd1'],
        'onlyPrd2': align['counts']['onlyInPrd2'],
        'codeRendered': csum['readyOkCount'],
        'codeMeanDiff': csum['meanDiffPct'],
        'codeMedianDiff': csum['medianDiffPct'],
        'p12MeanDiff': p12_diff['meanDiffPct'],
    },
    'records': viewer_records,
    'electron': electron_rows,
}

payload_json = json.dumps(viewer_payload, ensure_ascii=False).replace('</', '<\\/')

viewer_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SageOS 双原型 & Sanbao 代码全量像素审计审阅台</title>
<style>
  :root {{
    --bg: #f6f5f1; --surface: #ffffff; --raised: #efede8; --ink: #1b1a18;
    --muted: #6b6862; --border: #dedad2; --accent: #b83a2d; --ok: #1b6e42; --warn: #9a5b13;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--ink); }}
  header {{ position: sticky; top: 0; z-index: 20; background: var(--surface); border-bottom: 1px solid var(--border); padding: 12px 20px; display: flex; flex-wrap: wrap; align-items: center; gap: 12px; justify-content: space-between; }}
  header h1 {{ margin: 0; font-size: 16px; font-weight: 700; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; font-variant-numeric: tabular-nums; }}
  .pill {{ padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border); background: var(--raised); }}
  .pill strong {{ font-weight: 700; }}
  .layout {{ display: grid; grid-template-columns: 360px 1fr; height: calc(100vh - 58px); }}
  .sidebar {{ border-right: 1px solid var(--border); background: var(--surface); display: flex; flex-direction: column; overflow: hidden; }}
  .filters {{ padding: 12px; border-bottom: 1px solid var(--border); display: grid; gap: 8px; }}
  .filters input, .filters select {{ width: 100%; height: 32px; padding: 0 10px; border: 1px solid var(--border); border-radius: 6px; font-size: 13px; background: var(--surface); }}
  .filter-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
  .list {{ flex: 1; overflow-y: auto; padding: 6px; }}
  .item {{ width: 100%; text-align: left; border: 1px solid transparent; background: transparent; padding: 8px 10px; border-radius: 8px; cursor: pointer; display: flex; flex-direction: column; gap: 4px; margin-bottom: 2px; }}
  .item:hover {{ background: var(--raised); }}
  .item.active {{ background: #efeae2; border-color: var(--accent); }}
  .item-top {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 12px; font-variant-numeric: tabular-nums; }}
  .code-badge {{ font-weight: 700; font-family: ui-monospace, monospace; background: var(--raised); padding: 1px 6px; border-radius: 4px; border: 1px solid var(--border); }}
  .item-title {{ font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .diff-badge {{ font-size: 11px; padding: 1px 6px; border-radius: 999px; font-weight: 600; }}
  .diff-hi {{ background: #fbeae8; color: #9c2519; }}
  .diff-mid {{ background: #fcf3e3; color: #8c520d; }}
  .diff-low {{ background: #e8f5ee; color: #165e38; }}
  .main {{ overflow-y: auto; padding: 16px 20px; display: flex; flex-direction: column; gap: 14px; }}
  .toolbar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 16px; }}
  .tabs {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .tab-btn {{ height: 32px; padding: 0 12px; border: 1px solid var(--border); border-radius: 6px; background: var(--surface); cursor: pointer; font-size: 13px; }}
  .tab-btn.active {{ background: var(--ink); color: #fff; border-color: var(--ink); }}
  .metrics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; }}
  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }}
  .card h3 {{ margin: 0 0 6px; font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
  .kv {{ font-size: 13px; line-height: 1.55; font-variant-numeric: tabular-nums; }}
  .gallery {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 12px; }}
  .frame {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }}
  .frame-head {{ padding: 8px 12px; border-bottom: 1px solid var(--border); background: var(--raised); display: flex; justify-content: space-between; font-size: 12px; font-weight: 600; }}
  .frame-body {{ padding: 10px; background: #e9e7e2; display: flex; justify-content: center; align-items: flex-start; min-height: 240px; }}
  .frame-body img {{ max-width: 100%; height: auto; border: 1px solid var(--border); background: #fff; }}
  .missing {{ color: var(--muted); font-size: 13px; padding: 48px 12px; }}
  .slider-box {{ position: relative; max-width: 100%; overflow: hidden; border: 1px solid var(--border); background: #fff; user-select: none; }}
  .slider-box img {{ display: block; width: 100%; height: auto; }}
  .slider-top {{ position: absolute; inset: 0; overflow: hidden; }}
  .slider-divider {{ position: absolute; top: 0; bottom: 0; width: 2px; background: var(--accent); pointer-events: none; }}
  .slider-ctrl {{ width: 100%; margin-top: 8px; }}
</style>
</head>
<body>
<header>
  <h1>SageOS 全量原型 &amp; Sanbao 实跑像素审计台</h1>
  <div class="stats" id="topStats"></div>
</header>
<div class="layout">
  <aside class="sidebar">
    <div class="filters">
      <input id="q" type="search" placeholder="搜索屏号 / Screen ID / 标题 (例: A08e, A20c, 70)...">
      <div class="filter-row">
        <select id="layerFilter"><option value="">全部 Layer</option></select>
        <select id="kindFilter">
          <option value="">全部类型 (167)</option>
          <option value="matched_app">App 匹配屏 (146)</option>
          <option value="matched_spec">规范与原型 (5)</option>
          <option value="only_prd1">仅 PRD1 独有 (9)</option>
          <option value="only_prd2">仅 PRD2 独有 (7)</option>
          <option value="drawer">仅看抽屉屏</option>
          <option value="modal">仅看弹窗屏</option>
          <option value="btn_defect">仅看压扁/折行按钮</option>
        </select>
      </div>
      <div class="filter-row">
        <select id="sortBy">
          <option value="codeDiffDesc">按 Code↔PRD2 差异降序</option>
          <option value="p12DiffDesc">按 PRD1↔PRD2 差异降序</option>
          <option value="codeAsc">按屏号升序</option>
        </select>
        <select id="minDiff">
          <option value="0">差异率不限</option>
          <option value="10">Code diff ≥ 10%</option>
          <option value="20">Code diff ≥ 20%</option>
          <option value="50">Code diff ≥ 50%</option>
        </select>
      </div>
    </div>
    <div class="list" id="screenList"></div>
  </aside>
  <main class="main" id="detailPane"></main>
</div>

<script>
const DATA = {payload_json};
let selectedIdx = 0;
let viewMode = 'grid4';

function fmtPct(v) {{
  return v === null || v === undefined ? '—' : v.toFixed(2) + '%';
}}

function diffBadge(v) {{
  if (v === null || v === undefined) return '<span class="diff-badge">—</span>';
  const cls = v >= 40 ? 'diff-hi' : (v >= 15 ? 'diff-mid' : 'diff-low');
  return `<span class="diff-badge ${{cls}}">${{v.toFixed(2)}}%</span>`;
}}

function init() {{
  const s = DATA.summary;
  document.getElementById('topStats').innerHTML = `
    <span class="pill">PRD1: <strong>${{s.prd1Total}}</strong></span>
    <span class="pill">PRD2: <strong>${{s.prd2Total}}</strong></span>
    <span class="pill">配对: <strong>${{s.exactMatched}}</strong> (P1独:${{s.onlyPrd1}} / P2独:${{s.onlyPrd2}})</span>
    <span class="pill">Code实跑: <strong>${{s.codeRendered}}/148</strong> (均值 ${{s.codeMeanDiff}}% / 中位 ${{s.codeMedianDiff}}%)</span>
    <span class="pill">Electron app13: <strong>13</strong> 核心页</span>
  `;

  const layers = [...new Set(DATA.records.map(r => r.layer))].sort();
  const lf = document.getElementById('layerFilter');
  layers.forEach(l => {{
    const o = document.createElement('option');
    o.value = l; o.textContent = l;
    lf.appendChild(o);
  }});

  ['q', 'layerFilter', 'kindFilter', 'sortBy', 'minDiff'].forEach(id => {{
    document.getElementById(id).addEventListener('input', renderList);
    document.getElementById(id).addEventListener('change', renderList);
  }});
  renderList();
}}

function getFiltered() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const layer = document.getElementById('layerFilter').value;
  const kind = document.getElementById('kindFilter').value;
  const sortBy = document.getElementById('sortBy').value;
  const minDiff = Number(document.getElementById('minDiff').value || 0);

  let arr = DATA.records.filter(r => {{
    if (q && !(r.code.toLowerCase().includes(q) || r.screenId.toLowerCase().includes(q) || r.title.toLowerCase().includes(q))) return false;
    if (layer && r.layer !== layer) return false;
    if (kind === 'matched_app' && r.kind !== 'matched_app') return false;
    if (kind === 'matched_spec' && r.kind !== 'matched_spec') return false;
    if (kind === 'only_prd1' && r.kind !== 'only_prd1') return false;
    if (kind === 'only_prd2' && r.kind !== 'only_prd2') return false;
    if (kind === 'drawer' && !r.hasDrawer) return false;
    if (kind === 'modal' && !r.hasModal) return false;
    if (kind === 'btn_defect' && !(r.flatBtns > 0 || r.wrappedBtns > 0)) return false;
    if (minDiff > 0 && (r.codeVsPrd2Pct === null || r.codeVsPrd2Pct < minDiff)) return false;
    return true;
  }});

  arr.sort((a, b) => {{
    if (sortBy === 'codeDiffDesc') return (b.codeVsPrd2Pct ?? -1) - (a.codeVsPrd2Pct ?? -1);
    if (sortBy === 'p12DiffDesc') return (b.prd1VsPrd2Pct ?? -1) - (a.prd1VsPrd2Pct ?? -1);
    return a.code.localeCompare(b.code, 'zh-CN');
  }});
  return arr;
}}

let currentList = [];
function renderList() {{
  currentList = getFiltered();
  if (selectedIdx >= currentList.length) selectedIdx = 0;
  const listEl = document.getElementById('screenList');
  listEl.innerHTML = currentList.map((r, i) => `
    <button type="button" class="item ${{i === selectedIdx ? 'active' : ''}}" onclick="selectItem(${{i}})">
      <div class="item-top">
        <span><span class="code-badge">${{r.code}}</span> <small>${{r.viewport || ''}}</small></span>
        <span>Code:${{diffBadge(r.codeVsPrd2Pct)}}</span>
      </div>
      <div class="item-title" title="${{r.title}}">${{r.title}}</div>
    </button>
  `).join('');
  renderDetail();
}}

function selectItem(idx) {{
  selectedIdx = idx;
  renderList();
}}

function setMode(m) {{
  viewMode = m;
  renderDetail();
}}

function frameBox(title, src, extra) {{
  return `<div class="frame">
    <div class="frame-head"><span>${{title}}</span><span>${{extra || ''}}</span></div>
    <div class="frame-body">${{src ? `<img src="${{src}}" loading="lazy" alt="${{title}}">` : '<div class="missing">此侧无该画板资产</div>'}}</div>
  </div>`;
}}

function renderDetail() {{
  const pane = document.getElementById('detailPane');
  if (viewMode === 'electron13') {{
    pane.innerHTML = `
      <div class="toolbar">
        <div><strong>真实 Electron (dsh-app://app) 13 核心页探针总览</strong></div>
        <div class="tabs">
          <button class="tab-btn" onclick="setMode('grid4')">返回画板 4 图对比</button>
          <button class="tab-btn active" onclick="setMode('electron13')">Electron 13 实机对照</button>
        </div>
      </div>
      ${{DATA.electron.filter(e => e.id !== 'control-app-newtask-1440x900').map(e => `
        <div class="card">
          <h3>${{e.id}} · ${{e.appPage}} (${{e.screenId}}) · verdict=${{e.verdict}} (align=${{e.alignmentRatio}}, ctrl=${{e.controlRatio}}) · Cand↔PRD2=${{fmtPct(e.candVsPrd2Pct)}} · Cand↔Harness=${{fmtPct(e.candVsHarnessPct)}}</h3>
          <div class="gallery">
            ${{frameBox('PRD2 基线', e.baselineRel, '1440×900')}}
            ${{frameBox('真实 Electron 实机截图', e.candidateRel, e.verdict)}}
          </div>
        </div>
      `).join('')}}
    `;
    return;
  }}

  const r = currentList[selectedIdx];
  if (!r) {{
    pane.innerHTML = '<div class="card">没有匹配的画板记录</div>';
    return;
  }}

  const cr = r.codeRegions || {{}};
  const pr = r.p12Regions || {{}};
  const accStr = r.account ? `${{r.account.avatarText}} · ${{r.account.text}} (popup=${{r.account.ariaHaspopup}})` : '无侧栏';

  let bodyHtml = '';
  if (viewMode === 'slider_c2') {{
    bodyHtml = `
      <div class="card">
        <h3>交互叠影滑动对比：PRD2 原型（左） vs Sanbao 实跑代码（右）</h3>
        ${{r.prd2Img && r.codeImg ? `
          <div class="slider-box" id="sbox">
            <img src="${{r.codeImg}}" alt="Code">
            <div class="slider-top" id="stop" style="width:50%;"><img src="${{r.prd2Img}}" style="width:200%; max-width:none;" id="simgTop" alt="PRD2"></div>
            <div class="slider-divider" id="sdiv" style="left:50%;"></div>
          </div>
          <input type="range" min="0" max="100" value="50" class="slider-ctrl" oninput="updateSlider(this.value)">
        ` : '<div class="missing">需要同时具备 PRD2 与 Code 渲染图才可启动叠影滑块</div>'}}
      </div>`;
  }} else {{
    bodyHtml = `<div class="gallery">
      ${{frameBox('PRD1 原型（我方版本）', r.prd1Img, r.prd1Size || '')}}
      ${{frameBox('PRD2 原型（代码验收真源）', r.prd2Img, r.prd2Size || '')}}
      ${{frameBox('Sanbao 代码实跑 (upstream/main)', r.codeImg, fmtPct(r.codeVsPrd2Pct))}}
      ${{frameBox('像素差分热力图 (Code vs PRD2 / PRD1 vs PRD2)', r.hmC2Img || r.hmP12Img, r.hmC2Img ? 'Code↔PRD2' : 'PRD1↔PRD2')}}
    </div>`;
  }}

  pane.innerHTML = `
    <div class="toolbar">
      <div>
        <strong>${{r.code}} · ${{r.title}}</strong>
        <div style="font-size:12px;color:var(--muted);margin-top:2px;">ID: <code>${{r.screenId}}</code> · ${{r.layer}} · 路由页: ${{r.appPage}} · Scenario: <code>${{r.scenario || '—'}}</code></div>
      </div>
      <div class="tabs">
        <button class="tab-btn ${{viewMode==='grid4'?'active':''}}" onclick="setMode('grid4')">四图并排</button>
        <button class="tab-btn ${{viewMode==='slider_c2'?'active':''}}" onclick="setMode('slider_c2')">PRD2↔Code 叠影滑块</button>
        <button class="tab-btn" onclick="setMode('electron13')">Electron 13 实机探针</button>
      </div>
    </div>
    <div class="metrics-grid">
      <div class="card">
        <h3>Code ↔ PRD2 像素差异</h3>
        <div class="kv">全图: <strong>${{fmtPct(r.codeVsPrd2Pct)}}</strong> (PRD2 ${{r.prd2Size || '—'}})<br>侧栏:${{fmtPct(cr.sidebar)}} / 顶栏:${{fmtPct(cr.header_zone0)}}<br>主区:${{fmtPct(cr.main)}} / 抽屉:${{fmtPct(cr.drawer_400)}}</div>
      </div>
      <div class="card">
        <h3>PRD1 ↔ PRD2 像素差异</h3>
        <div class="kv">全图: <strong>${{fmtPct(r.prd1VsPrd2Pct)}}</strong> (P1 ${{r.prd1Size || '—'}})<br>侧栏:${{fmtPct(pr.sidebarPct)}} / 顶栏:${{fmtPct(pr.topbarPct)}}<br>主区:${{fmtPct(pr.mainCanvasPct)}} / 抽屉:${{fmtPct(pr.rightDrawerPct)}}</div>
      </div>
      <div class="card">
        <h3>Code Computed DOM 快照</h3>
        <div class="kv">Zone0: <strong>${{r.zone0}}</strong> · Radius: <strong>${{r.cssRadius || '—'}}</strong><br>压扁钮(&le;23px): <strong>${{r.flatBtns}}</strong> · 折行钮: <strong>${{r.wrappedBtns}}</strong><br>Account: ${{accStr}}</div>
      </div>
    </div>
    ${{bodyHtml}}
  `;

  if (viewMode === 'slider_c2') updateSlider(50);
}}

function updateSlider(val) {{
  const top = document.getElementById('stop');
  const div = document.getElementById('sdiv');
  const img = document.getElementById('simgTop');
  const box = document.getElementById('sbox');
  if (!top || !div || !img || !box) return;
  const pct = Math.max(1, Math.min(99, Number(val)));
  top.style.width = pct + '%';
  div.style.left = pct + '%';
  img.style.width = (10000 / pct) + '%';
}}

init();
</script>
</body>
</html>"""

(REPORTS_DIR / 'visual-diff-viewer.html').write_text(viewer_html, encoding='utf-8')
print('Generated all 4 deliverables successfully:')
for f in sorted(REPORTS_DIR.iterdir()):
    print(f'  {f.name}: {f.stat().st_size:,} bytes')
