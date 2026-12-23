#!/usr/bin/env python3
"""
Builds the master summary Markdown (`00-审计结果总览.md`) and packages all core
deliverables + portable relative visual assets cleanly inside:
  .audit/prd-code-diff/desktop-package/Sage-PRD-Code-Audit-20261223/
Ready to be copied as one self-contained folder to ~/Desktop.
"""
import json
import pathlib
import re
import shutil
from datetime import datetime

ROOT = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
REPORTS = ROOT / 'reports'
PKG = ROOT / 'desktop-package/Sage-PRD-Code-Audit-20261223'

if PKG.exists():
    shutil.rmtree(PKG)
PKG.mkdir(parents=True, exist_ok=True)
ASSETS = PKG / 'assets'
(ASSETS / 'renders').mkdir(parents=True, exist_ok=True)
(ASSETS / 'diffs').mkdir(parents=True, exist_ok=True)
(ASSETS / 'live-electron/app13').mkdir(parents=True, exist_ok=True)

# 1. Generate 00-审计结果总览.md
now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
summary_md = f"""# SageOS 双 Stitch 原型像素级对比 & Sanbao 代码严格审计总览

- **生成时间**: {now_str}
- **只读与真源口径**:
  - **PRD1（我方版本）**: Stitch Project `14193097608986504913`（`Remix of SageOS`，全量 **160** 屏 + **31** 份工程与画布资产）
  - **PRD2（同伴版本 · 当前代码第一验收真源）**: Stitch Project `11167952065278097692`（`SageOS_APP_V2.0`，全量 **158** 屏 + **32** 份工程与画布资产）
  - **被审计代码（Sanbao）**: `https://github.com/zjgulai/Sanbao` `upstream/main` @ Commit `6193a9939794da73eb613c97a9ee4b63d8d7b9da`（离线只读 `git archive` 审计；原工作区停留在 `feat/store-workflows` 且审计期间**零改动**）

---

## 一、核心交付物导航（本文件夹可整体拷贝/分享使用）

| 文件 / 目录 | 说明 | 打开建议 |
| :--- | :--- | :--- |
| [00-审计结果总览.md](./00-审计结果总览.md) | 本文档：全局执行结论、三方校验、P0/P1/P2 缺陷清单与合入路线图 | 任意 Markdown 编辑器 / IDE |
| [01-PRD1-vs-PRD2-Full-Comparison.md](./01-PRD1-vs-PRD2-Full-Comparison.md) | **双原型全量对比报告**：三方交叉校验、双向分叉裁定表、9+7 独有屏及 **151** 组逐屏像素与区域差分表 | Markdown 编辑器 |
| [02-Sanbao-Code-vs-PRD2-Strict-Audit.md](./02-Sanbao-Code-vs-PRD2-Strict-Audit.md) | **代码严格审计报告（主整改依据）**：148 屏独立渲染 + Electron 13 实机交叉验证 + 22 `[待新增]` 落点 + 18 条 6 要素缺陷 + **148** 屏全量映射与像素审计表 | Markdown 编辑器 |
| [03-Code-to-PRD1-Delta-Assessment.md](./03-Code-to-PRD1-Delta-Assessment.md) | **Code 向 PRD1 合入增量评估**：可零改复用模块、5 个单点全局收口杠杆及 PRD1 独有 9 屏前端/DTO 工作量拆分 | Markdown 编辑器 |
| [04-PRD1-Superior-Features-Protection.md](./04-PRD1-Superior-Features-Protection.md) | **PRD1 反超项防劣化覆盖保护清单**：151 组交互/表单缩水、数字口径矛盾、24 屏双高亮/A11y 退化、微观几何映射、9 独有屏闭环依赖及表 A/B/C 分流表 | Markdown 编辑器 |
| [visual-diff-viewer.html](./visual-diff-viewer.html) | **离线可视化像素审阅台**：支持 Layer/类型/差异度筛选、四图并排（PRD1/PRD2/Code/热力图）、PRD2↔Code 叠影滑块及 Electron 13 实机对照 | 浏览器直接双击打开（已打包 `./assets/` 图片） |
| `assets/` | 自包含离线静态图像库（`renders/` `67M` + `diffs/` `24M` + `live-electron/app13/` `4.3M`） | 由报告及 HTML 自动引用 |

---

## 二、核心结论速览

### 1. 三方交叉校验（线上 PRD2 ↔ 仓内 `baseline/2.7` ↔ 线上 PRD1）
- **HTML 业务主体**：线上 PRD2 (`158` 屏) 与 Sanbao 仓内 `assets/stitch-design-system/baseline/2.7/` (`158` 屏) 的 `<body>` 归一化 HTML **158 / 158 (100%) 字节一致**（`0` 缺失，`0` 多余）。
- **配置与增量漂移**：线上 PRD2 在 `118` 屏 `<head>` 新增 10 项色板 Token（扩展至 50 色 / 79 Tailwind Key），在 `82` 屏将视口元数据改为 `1440×1024`，并新增 1 份画布指令文件 `.canvas/text/text-4f021e3e.txt`（锁定 `79–81 / 73 / 78` 至 `Sage v0.2.11` 与 `1440×900`）。
- **工程文档真源**：PRD2 的对齐规范与矩阵文档已更新为 `148` App 屏 + `apps/sage-shell/src/domain/evo-contracts.ts`；PRD1 的两份 Markdown 规范文档仍停留在旧版 `122` 屏与 `shared/evo-contracts.ts`。

### 2. 双原型全量像素与规则对比（PRD1 160 ↔ PRD2 158）
- **拓扑对齐**：`Exact_Matched = 151`（含 5 张 Layer 0 规范/原型板 + 146 张 App 屏），`Only_in_PRD1 = 9`，`Only_in_PRD2 = 7`，`Renamed_or_Split = 0`。
- **像素差分均值**：全量 `151` 组均值 **`17.944%`**（中位 `9.826%`）；排除 `87` 组视口声明差异后，**64 组同视口真实均值 `13.157%`（中位 `9.216%`，`0.024%–92.395%`）**。
- **双版融合裁定摘要**（建议合取双方长处）：
  - **采纳 PRD1 UI 精修**：补齐按钮 `h-8/h-9/h-7` 减少被 `text-box: trim-both` 压扁的按钮（`<=23px` 仅 `167` 个 vs PRD2 `739` 个）；底栏 `border-t` 1:1 对称率提升（`51.1%` vs PRD2 `29.6%`）；`36×22px` 开关 100% 统一（`40/40` vs PRD2 6 种尺寸）；`<button aria-haspopup="menu">` 语义完整且禁双高亮（PRD2 有 `20` 屏同时高亮 `全部任务` 与选中任务）；保持 `fashion-editorial = 10px / sage = 14px` 圆角方向（与现有代码一致，PRD2 在 `sage-craft.css` 中对调）；**合入 PRD1 独有 `9` 屏**（`A13b` 账单流水与退款明细、`DS3-A05d/A05e/A07f/A08f/A10c`、`DS2-A10d`、`S2-24`、`DS2-Cards`）。
  - **采纳 PRD2 Wave 8 规范**：50 色 / 79 Tailwind 扩展色板；53 席标准专家实名且**幽灵人名清零**（`0` vs PRD1 `53` 屏「林溪」）；**/Users/ 路径清零**（`0` vs PRD1 `3` 屏）；`20/20` 设置页统一 12 项 `<nav aria-label="设置导航">`；右侧 `400px` 直角零阴影抽屉与 `domain/evo-contracts.ts` 口径；**保留 PRD2 独有 App 核心能力 `A08f` 与 `A20c`**。

### 3. Sanbao (`upstream/main` @ `6193a993`) 双轨实跑审计总评
- **全量 148 屏独立无头审计**（`dist/web-harness/` 单屏隔离防 `window.name` 串写）：
  - `readyOk = 148 / 148`，0 console/page errors，0 横向溢出，0 幽灵人名。
  - 像素差：均值 **`19.842%`**，中位 **`12.517%`**（min `4.388%` [`01`] ~ max `98.994%` [`A02b`]）；同视口 `67` 屏中位 `13.835%` / 均值 `15.805%`。
  - **结构性根因**：15 张 `400px` 抽屉屏代码未绘制背景遮罩 `scrim`（导致主区+侧栏全图 `diff` 飙至 `74.7%–99.0%`，而抽屉内部本体差仅 `10.35%–33.41%`）；全部 93 个列表/表单页均把 Zone 0 放在独立 `42px .shell-topline` 整行顶栏而非内联到 `PageHeader` 右上角（`zone0InlinePageHeaderCount = 0`）。
- **真实 Electron (`dsh-app://app`) `app13` 13 屏实机探针**：
  - `8 passed` / `4 invalid`（因公共壳层导致对照组 `alignmentRatio >= 0.90`） / `1 failed`（`app13-experts` `0.885`）。
  - 实机与 Harness 差异 `0.883%–14.89%`，与 PRD2 基线差 `6.971%–16.974%`，印证了 Harness 高度可信并捕出实机独有缺陷（扩展实机污染、`workflow` 底部卡在 `loading`、`settings-billing` 停在外观页）。
- **综合评分**：**78 / 100**。

---

## 三、重点问题（P0 / P1 / P2）摘要清单

| 级别 | 编号 | 对应 PRD2 屏号 | 核心问题与实测证据 | 主要源码落点 |
| :--- | :--- | :--- | :--- | :--- |
| **P0** | `P0-01` | `A14 / A16 / A16b / A17 / A18b / 27` | 卖家可见 UI 直接泄露 `dsh-plugin-seller-protocol`、`@deepseek-ai/dsh-experimental-translator`、`arm64 裁剪验证`、`mcp:github/amazon_sp_api/exa_search`、`社区市场`、`nexscope`、`kb-agent-qa`、`NativeAgent知识库`、`JSON 导入`、`Skills装配`、`Case Control` | `plugin-inventory-projection.ts`, `installed-plugins-section.tsx:269-279`, `extension-items.tsx:45-48`, `mcp-preset-templates.ts`, `mcp-form-v2.tsx:341`, `expert-registry.generated.ts:32`, `harness-m61-autodrive.ts:175` |
| **P0** | `P0-02` | `A08e` | Harness 与默认配信未装配 `SessionSentimentWorkflowCard` 与 `complianceGate`（「导出报告」未被律衡门禁锁住，缺样本三档与 5 专家接力） | `harness-scenario-presets-h1.ts:175-220`, `content-review-card.tsx:97-124` |
| **P0** | `P0-03` | `A08f` | 仅渲染 `2/4` 确定性核算卡，缺「头程材积重」「1688 阶梯采购报价」及底部行动条，标题带开发期前缀 `演示剧本 ·` | `harness-scenario-presets-h1.ts:62-173`, `DeterministicCalculatorCard.tsx:72` |
| **P0** | `P0-04` | `70` | 绝对定位 `.shell-topline` **物理重叠盖住右上角 `+ 添加模型` 主按钮**；推理路由卡被压至 900px 折线以下 | `styles-v2-shell.ts:20`, `settings-models-pane.tsx:351-367` |
| **P0** | `P0-05` | `A17` | `.market-card-actions` 缺 `flex-wrap: wrap`，4 按钮将「立即重启 Sage」挤出卡片右边框 | `styles-overhaul.ts:552` |
| **P0** | `P0-06` | `03` | 引导卡 + 知识提示条 + 10 类场景网格叠加 `justify-content: center`，将「上午好」问候标题顶出首屏上方 | `desktop-home-content.tsx:161-330`, `styles-v2-shell.ts:17` |
| **P0** | `P0-07` | `A01 / A13` | Electron 实机 `app13-workflow` 底部卡在 `正在连接云端 Store…`；`app13-settings-billing` 落在了 `外观与显示 (68)` | `store-workflow-section.tsx:597-600`, `extensions-page.tsx` |
| **P1** | `P1-01` | `A08c / A17 / 03` | `evo-contracts.ts` 中 `ConnectorInstanceDTO`、`parseKnowledgeSelectionIntent`、`BUSINESS_ACTION_INTENTS`、`metricValue`、`roasFromBackend` 在 `product/` 消费为 `0` | `domain/evo-contracts.ts:24,231,273,278,376` |
| **P1** | `P1-02` | `A10a / A13 / 65` | `session-rail-sections.tsx:245` 提示条拼接明文 `requestId`；全仓 `10` 处 `Credits` 首字母大写未全小写 | `session-rail-sections.tsx:245`, `store-run-lifecycle-cards.tsx` 等 |
| **P1** | `P1-03` | `11 核心列表页` | `zone0InlinePageHeader = 0` vs `zone0ToplineBar = 93`（42px 顶栏整体下压主画布） | `desktop/page.tsx:486`, `ui/page-header.tsx`, `styles-v2-shell.ts:15` |
| **P1** | `P1-04` | `15 张抽屉 + DS1-A3/A4` | 400px 抽屉缺背景 scrim 造成 74.7%–99.0% 全图差异；`A20c` 缺分项四态回执与七维门禁且主区搜索框被裁切 | `styles-plugin-drawer.ts`, `access-plan-pairing-drawer.tsx` |
| **P1** | `P1-05` | `32 / 32b / 55b / A18b` | `32/32b` 由弹窗降级为整页向导；`A18b` 内联展开高 `988px` 突破视口；`55b` 无模糊遮罩 | `new-expert-wizard-page.tsx`, `mcp-form-v2.tsx`, `excel-diff-panel.tsx` |
| **P1** | `P1-06` | `79 / 80 / 81 / 68` | 设置侧栏多出 `返回应用 / 搜索设置 / 3 组标题`；Wave M4 裁减 `79/80` 组织成员表与 4 KPI 磁贴 | `settings-view.tsx:141-168`, `enterprise-governance-views.tsx` |
| **P1** | `P1-07` | `143 屏带侧栏页面` | 左栏多了 `用量` 项；左下角全部渲染为 **`账` + `已登录` + `aria-haspopup="dialog"`**（PRD2 为 `李` + `本期已用 1,180 credits` + `menu`） | `desktop-sidebar-shell.tsx:520-524`, `sidebar-account-entry.tsx:183-188` |
| **P2** | `P2-01` | `70 / 71 / 78 / A18b 等 74 屏` | 检出 **`103` 个 `<=23px` 压扁按钮**（`.session-title-edit`、`sage-suggestion-chip`、市场子 Tab）与 **`9` 个折行按钮**（含 `71` 「添加记忆」`52×73px`） | `styles-shell.ts:221`, `ui/styles-craft.ts:16` |
| **P2** | `P2-02` | `全量 148 屏` | `1,203` 个 `border-t` 底栏仅 `14` 个满足上下 1:1 对称边距（其余 `1,189` 处不对称） | `styles-overhaul.ts:552`, `styles-shell.ts` |
| **P2** | `P2-03` | `全仓 CSS / 68 / 48` | `12` 处 `opacity < 1.0` 规则违规；`68` 实时预览区 / `48` 审批卡 / `A20c` 存在实线盒套盒；多文件单视图多 `primary-button` | `styles-v2-foundation.ts`, `styles-overhaul.ts:527`, `styles-shell.ts:341-360`, `styles-ui.ts:155` |
| **P2** | `P2-04` | `03 / 03c / 68 / T01–T09` | 代码 `theme-tokens.ts` (`fashion-editorial=10px / sage=14px`) 与 **PRD1 一致**，与 PRD2 CSS 对调项建议保持代码反改 PRD2 | `product/theme-tokens.ts:115,290` |

---

## 四、整改与双版合入落地路线图（共约 8 人日）

1. **Wave 1 · 红线清零与功能真值修复（1.5 天）**：清零扩展区/专家卡内部协议与非官方源；加 `flex-wrap` 修 `A17` 按钮溢出；接入 `evo-contracts.ts` 未消费守卫；修复 Electron `app13-settings-billing` 初始路由与 `StoreWorkflowSection` loading；补齐 `A08e`/`A08f` 交付卡片。
2. **Wave 2 · 壳层与降噪工艺全局收口（3.0 天）**：`PageHeader` 内联 Zone 0（同步消灭 `70` 按钮遮挡与 `03` 标题溢出）；统一 `AccountEntry`（`menu` + 头像/额度）；收敛 `text-box` 修复 `103` 个扁钮与 `71` 「添加记忆」折行；统一抽屉 scrim 与 `32/32b/A18b` 居中模态；替换 `opacity` 并拆除实线盒套盒。
3. **Wave 3 · 吸纳 PRD1 独有 `9` 屏与文档闭环（3.5 天）**：补建 `A13b` 账单流水+退款明细及 CSV 导出、补齐 `DS3-*` 报价过期/充值续跑/部分交付/申诉判定及 `DS2-A10d` 补充材料弹窗，并将双版工程文档统一更新至全量口径。
"""

(REPORTS / '00-审计结果总览.md').write_text(summary_md, encoding='utf-8')
(PKG / '00-审计结果总览.md').write_text(summary_md, encoding='utf-8')

# 2. Rewrite 01, 02, 03, 04 into PKG with portable ./assets/ relative paths
abs_prefix = 'file:///Users/ll/Documents/Sage/.audit/prd-code-diff/'
for fname in (
    '01-PRD1-vs-PRD2-Full-Comparison.md',
    '02-Sanbao-Code-vs-PRD2-Strict-Audit.md',
    '03-Code-to-PRD1-Delta-Assessment.md',
    '04-PRD1-Superior-Features-Protection.md',
):
    txt = (REPORTS / fname).read_text(encoding='utf-8')
    txt = txt.replace(abs_prefix + 'renders/', './assets/renders/')
    txt = txt.replace(abs_prefix + 'diffs/', './assets/diffs/')
    txt = txt.replace(abs_prefix + 'live-electron/', './assets/live-electron/')
    txt = re.sub(r'(?<!assets/)diffs/code-vs-prd2/', './assets/diffs/code-vs-prd2/', txt)
    txt = re.sub(r'(?<!assets/)live-electron/app13/', './assets/live-electron/app13/', txt)
    (PKG / fname).write_text(txt, encoding='utf-8')

# 3. Rewrite visual-diff-viewer.html into PKG with portable ./assets/ paths
vhtml = (REPORTS / 'visual-diff-viewer.html').read_text(encoding='utf-8')
vhtml = vhtml.replace('../renders/', './assets/renders/')
vhtml = vhtml.replace('../diffs/', './assets/diffs/')
vhtml = vhtml.replace('../live-electron/', './assets/live-electron/')
(PKG / 'visual-diff-viewer.html').write_text(vhtml, encoding='utf-8')

# 4. Copy required image & summary assets cleanly
shutil.copytree(ROOT / 'renders', ASSETS / 'renders', dirs_exist_ok=True)
shutil.copytree(ROOT / 'diffs', ASSETS / 'diffs', dirs_exist_ok=True)
for fp in (ROOT / 'live-electron/app13').iterdir():
    if fp.suffix in ('.png', '.json'):
        shutil.copy2(fp, ASSETS / 'live-electron/app13' / fp.name)

# 5. Verify all relative markdown links and asset references in PKG
broken = []
for md in PKG.glob('*.md'):
    txt = md.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\((\./[^)]+)\)', txt):
        target = (PKG / m.group(1)).resolve()
        if not target.exists():
            broken.append((md.name, m.group(1)))
assert not broken, f'Broken relative links: {broken}'
print('Staged package successfully at:', PKG)
print('Files in root of PKG:', sorted([p.name for p in PKG.iterdir()]))
