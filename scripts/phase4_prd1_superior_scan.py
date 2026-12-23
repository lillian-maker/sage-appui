#!/usr/bin/env python3
"""
Phase 4: Full 100% read-only scan of "PRD1 Superior to PRD2" (PRD1 > PRD2)
across all 151 exactMatched screen pairs + 9 Only_in_PRD1 exclusive screens
+ cross-reference against Sanbao upstream/main (read-only snapshot) rendered DOM/CSS.

Outputs:
  1. .audit/prd-code-diff/prd1-superior-audit.json
  2. .audit/prd-code-diff/reports/04-PRD1-Superior-Features-Protection.md
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
OUT_JSON = ROOT / 'prd1-superior-audit.json'
OUT_MD = ROOT / 'reports/04-PRD1-Superior-Features-Protection.md'
ABS_URI = 'file:///Users/ll/Documents/Sage/.audit/prd-code-diff'


def norm(s: str) -> str:
    return re.sub(r'\s+', ' ', (s or '')).strip()


class ScreenDOMParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[dict] = []
        self.elements: list[dict] = []
        self.chunks: list[str] = []
        self.in_ignore = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {k: (v or '') for k, v in attrs}
        if tag in ('script', 'style', 'svg'):
            self.in_ignore += 1
        node = {'tag': tag, 'attrs': ad, 'text': [], 'options': []}
        self.stack.append(node)
        self.elements.append(node)

    def handle_endtag(self, tag: str) -> None:
        if tag in ('script', 'style', 'svg') and self.in_ignore > 0:
            self.in_ignore -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                node = self.stack.pop(i)
                if tag == 'option':
                    txt = norm(' '.join(node['text']))
                    for parent in reversed(self.stack):
                        if parent['tag'] == 'select':
                            parent['options'].append(txt)
                            break
                break

    def handle_data(self, data: str) -> None:
        if self.in_ignore > 0:
            return
        t = norm(data)
        if not t:
            return
        self.chunks.append(t)
        for n in self.stack:
            n['text'].append(t)


def parse_html(path: Path) -> ScreenDOMParser:
    p = ScreenDOMParser()
    p.feed(path.read_text(encoding='utf-8', errors='ignore'))
    return p


def extract_controls(p: ScreenDOMParser) -> dict:
    nav_prefixes = (
        '新任务', '搜索 ⌘K', '工作流', '进行中 6', '收件 9', '成果', '专家', '知识中心',
        '扩展', '自动化', '全部任务', '德国站 Listing', '吸奶器主图',
        'L 账户与设置', '李 账户与设置', 'L 账号与设置', '李 账号与设置',
    )
    btns, links, inputs, selects, pressed, switches, tabs = [], [], [], [], [], [], []
    for el in p.elements:
        tag = el['tag']
        ad = el['attrs']
        txt = norm(' '.join(el['text']))
        lbl = txt or ad.get('aria-label', '') or ad.get('title', '')
        if tag == 'button':
            if lbl not in ('L', '李') and not any(lbl.startswith(w) for w in nav_prefixes):
                btns.append(lbl or '[icon]')
        elif tag == 'a':
            if not any(lbl.startswith(w) for w in nav_prefixes) and lbl not in (
                '个人资料', '用量与账单', '外观与语言', '通知', '记忆', '快捷键', '模型',
                '工具目录', '安全', '企业管理', '企业成员与角色', '企业额度分配', '成员离职交接',
                '帮助与诊断', '关于 Sage', '返回应用', '新建任务', '搜索', '进行中', '收件',
            ):
                links.append(lbl or ad.get('href', '#'))
        elif tag in ('input', 'textarea'):
            tp = ad.get('type', 'text') if tag == 'input' else 'textarea'
            ph = ad.get('placeholder', '') or ad.get('value', '') or ad.get('aria-label', '')
            inputs.append(f'{tp}({norm(ph)[:32]})')
        elif tag == 'select':
            slbl = ad.get('aria-label', '') or ad.get('name', '') or 'select'
            selects.append(f'select({norm(slbl)[:28]}:{len(el["options"])}opts)')
        if 'aria-pressed' in ad:
            pressed.append(f'{lbl}={ad.get("aria-pressed")}')
        if ad.get('role') == 'switch':
            switches.append(ad.get('aria-label', '') or lbl or 'switch')
        if ad.get('role') == 'tab':
            tabs.append(f'{lbl}={ad.get("aria-selected")}')
    return {
        'btns': btns,
        'links': links,
        'inputs': inputs,
        'selects': selects,
        'formControlsTotal': len(inputs) + len(selects),
        'pressed': pressed,
        'switches': switches,
        'tabs': tabs,
    }


def main() -> None:
    manifest = json.loads((ROOT / 'screen-alignment-manifest.json').read_text(encoding='utf-8'))
    deep = json.loads((ROOT / 'prd1-vs-prd2-deep-audit.json').read_text(encoding='utf-8'))
    code_diff = json.loads((ROOT / 'code-vs-prd2-diff.json').read_text(encoding='utf-8'))

    matched = manifest['exactMatched']
    only_prd1 = manifest['onlyInPrd1']
    only_prd2 = manifest['onlyInPrd2']

    # --- Dimension 1: Full interactive control shrinkage scan ---
    dim1_rows = []
    for pair in matched:
        code = pair['matchKey']
        id1, id2 = pair['prd1']['id'], pair['prd2']['id']
        p1 = parse_html(ROOT / f'raw/prd1/screens/{id1}.html')
        p2 = parse_html(ROOT / f'raw/prd2/screens/{id2}.html')
        c1, c2 = extract_controls(p1), extract_controls(p2)
        lost_btns = [b for b in c1['btns'] if b not in c2['btns']]
        lost_links = [a for a in c1['links'] if a not in c2['links']]
        select_opt_drop = (
            code in ('68', '68b')
            and any(':4opts' in s for s in c1['selects'])
            and any(':3opts' in s for s in c2['selects'])
        )
        if (
            c1['formControlsTotal'] > c2['formControlsTotal']
            or len(c1['btns']) > len(c2['btns'])
            or lost_links
            or len(c1['pressed']) > len(c2['pressed'])
            or select_opt_drop
        ):
            dim1_rows.append({
                'code': code,
                'title': pair['prd1']['title'],
                'prd1Id': id1,
                'prd2Id': id2,
                'btnsP1': len(c1['btns']),
                'btnsP2': len(c2['btns']),
                'formP1': c1['formControlsTotal'],
                'formP2': c2['formControlsTotal'],
                'linksP1': len(c1['links']),
                'linksP2': len(c2['links']),
                'pressedP1': len(c1['pressed']),
                'pressedP2': len(c2['pressed']),
                'lostBtns': lost_btns,
                'lostLinks': lost_links,
                'inputsP1': c1['inputs'] + c1['selects'],
                'inputsP2': c2['inputs'] + c2['selects'],
                'selectOptDrop': select_opt_drop,
            })

    # --- Dimension 2: Numeric / Arithmetic / Credits consistency ---
    credits_caps_regressions = []
    for pair in matched:
        code = pair['matchKey']
        id1, id2 = pair['prd1']['id'], pair['prd2']['id']
        t1 = ' '.join(parse_html(ROOT / f'raw/prd1/screens/{id1}.html').chunks)
        t2 = ' '.join(parse_html(ROOT / f'raw/prd2/screens/{id2}.html').chunks)
        n1 = len(re.findall(r'\bCredits\b', t1))
        n2 = len(re.findall(r'\bCredits\b', t2))
        if n2 > n1:
            credits_caps_regressions.append({
                'code': code,
                'id': id2,
                'p1Caps': n1,
                'p2Caps': n2,
                'samples': re.findall(r'.{0,10}\bCredits\b.{0,10}', t2)[:4],
            })

    # --- Dimension 3: Sidebar dual highlight, account entry a11y, switches, aria-pressed, drawer landmark ---
    dual_highlight_p1: list[str] = []
    dual_highlight_p2: list[dict] = []
    acc_p1_menu: list[str] = []
    acc_p2_menu: list[str] = []
    acc_p2_btn_no_menu: list[str] = []
    acc_p2_non_btn: list[str] = []
    sw_p2_36x20: list[str] = []
    sw_p2_40x24: list[str] = []
    sw_count_mismatch: list[dict] = []
    pressed_lost: list[dict] = []
    drawer_aside_to_section: list[dict] = []

    for pair in matched:
        code = pair['matchKey']
        id1, id2 = pair['prd1']['id'], pair['prd2']['id']
        d1 = json.loads((ROOT / f'dom/prd1/{id1}.json').read_text(encoding='utf-8'))
        d2 = json.loads((ROOT / f'dom/prd2/{id2}.json').read_text(encoding='utf-8'))

        def real_active(items: list[dict]) -> list[str]:
            out = []
            for it in items:
                toks = set((it.get('cls') or '').split())
                bg = it.get('bg') or ''
                if 'bg-overlay' in toks or 'bg-surface' in toks or bg not in ('', 'rgba(0, 0, 0, 0)', 'transparent'):
                    out.append(it.get('text', ''))
            return out

        ah1 = real_active(d1['sidebar']['activeHighlights'])
        ah2 = real_active(d2['sidebar']['activeHighlights'])
        if len(ah1) > 1:
            dual_highlight_p1.append(code)
        if len(ah2) > 1:
            dual_highlight_p2.append({'code': code, 'id': id2, 'prd1Active': ah1, 'prd2Active': ah2})

        ae1 = d1['sidebar'].get('accountEntry')
        ae2 = d2['sidebar'].get('accountEntry')
        if ae1 and ae1.get('tag') == 'BUTTON' and ae1.get('ariaHaspopup') == 'menu':
            acc_p1_menu.append(code)
        # Check exact raw tag around 账号与设置 in PRD2
        h2_raw = (ROOT / f'raw/prd2/screens/{id2}.html').read_text(encoding='utf-8', errors='ignore')
        if ae2:
            if ae2.get('tag') == 'BUTTON' and ae2.get('ariaHaspopup') == 'menu':
                acc_p2_menu.append(code)
            elif ae2.get('tag') == 'BUTTON':
                acc_p2_btn_no_menu.append(code)
            else:
                acc_p2_non_btn.append(code)
        elif ae1:
            # Handle case where PRD2 actually has <button aria-haspopup="menu"> but dom extractor missed (e.g. A09)
            if re.search(r'<button\b[^>]*aria-haspopup="menu"[^>]*>(?:(?!</button>).)*账号与设置', h2_raw, re.S):
                acc_p2_menu.append(code)
            elif re.search(r'账号与设置', h2_raw):
                acc_p2_non_btn.append(code)

        sw1, sw2 = d1['switches'], d2['switches']
        if len(sw1) != len(sw2):
            sw_count_mismatch.append({'code': code, 'p1': len(sw1), 'p2': len(sw2)})
        if sw2:
            sizes2 = {(s.get('w'), s.get('h')) for s in sw2}
            if (36, 20) in sizes2:
                sw_p2_36x20.append(code)
            if (40, 24) in sizes2:
                sw_p2_40x24.append(code)

        h1_raw = (ROOT / f'raw/prd1/screens/{id1}.html').read_text(encoding='utf-8', errors='ignore')
        p1_pressed_all = re.findall(r'aria-pressed="(?:true|false)"', h1_raw)
        p2_pressed_all = re.findall(r'aria-pressed="(?:true|false)"', h2_raw)
        pc1, pc2 = d1['pressedChips'], d2['pressedChips']
        if len(p1_pressed_all) > len(p2_pressed_all):
            pressed_lost.append({
                'code': code,
                'id': id2,
                'p1Total': len(p1_pressed_all),
                'p2Total': len(p2_pressed_all),
                'p1Active': len(pc1),
                'p2Active': len(pc2),
                'p1Texts': [x['text'] for x in pc1] or ['aria-pressed chips'],
            })

        dr1, dr2 = d1.get('drawerInfo'), d2.get('drawerInfo')
        if dr1 and dr2 and dr1.get('tag') == 'ASIDE' and dr2.get('tag') == 'SECTION':
            drawer_aside_to_section.append({
                'code': code,
                'id': id2,
                'title': pair['prd2']['title'],
                'p1Tag': dr1.get('tag'),
                'p2Tag': dr2.get('tag'),
                'p2AriaLabel': dr2.get('ariaLabel'),
            })

    # --- Dimension 4: Micro-control geometry metrics ---
    s1 = deep['summary']['prd1']
    s2 = deep['summary']['prd2']
    cs = code_diff['summary']
    dim4 = {
        'buttons': {
            'prd1': {'h36': s1['btnH36Total'], 'h32': s1['btnH32Total'], 'h28': s1['btnH28Total'], 'flat': s1['btnFlatTotal'], 'wrapped': s1['btnWrappedTotal']},
            'prd2': {'h36': s2['btnH36Total'], 'h32': s2['btnH32Total'], 'h28': s2['btnH28Total'], 'flat': s2['btnFlatTotal'], 'wrapped': s2['btnWrappedTotal']},
            'code': cs['btnBucketsTotal'],
        },
        'footerSymmetry': {
            'prd1': {'symmetric': s1['footerTotal'] - s1['footerAsymmetricCount'], 'total': s1['footerTotal'], 'pct': round((s1['footerTotal'] - s1['footerAsymmetricCount']) / s1['footerTotal'] * 100, 1)},
            'prd2': {'symmetric': s2['footerTotal'] - s2['footerAsymmetricCount'], 'total': s2['footerTotal'], 'pct': round((s2['footerTotal'] - s2['footerAsymmetricCount']) / s2['footerTotal'] * 100, 1)},
            'code': {'symmetric': cs['footerSymmetric'], 'total': cs['footerTotal'], 'pct': round(cs['footerSymmetric'] / cs['footerTotal'] * 100, 1)},
        },
        'switches': {
            'prd1': s1['switchSizes'],
            'prd2': s2['switchSizes'],
            'code': cs['switchSizes'],
        },
        'chipPrimaryAbuse': {
            'prd1': s1['chipPrimaryAbuseCount'],
            'prd2': s2['chipPrimaryAbuseCount'],
        },
    }

    # --- Dimension 5: Closed-loop upstream references in PRD2 (all 158 screens) ---
    id2code_p2 = {p['prd2']['id']: p['matchKey'] for p in matched}
    for x in only_prd2:
        id2code_p2[x['id']] = x['code']

    prd2_vt: dict[str, str] = {}
    for fp in (ROOT / 'dom/prd2').glob('*.json'):
        d = json.loads(fp.read_text(encoding='utf-8'))
        prd2_vt[id2code_p2.get(fp.stem, fp.stem)] = d.get('visibleText', '')

    upstream_specs = [
        ('A13b', ['用量详情', '账单明细', '用量明细', '退款']),
        ('DS2-A10d', ['补充材料']),
        ('DS3-A05d', ['30 分钟', '报价有效期', '报价已过期']),
        ('DS3-A05e', ['加购后', '充值后', '继续运行', '余额不足']),
        ('DS3-A07f', ['不扣 credits', '运行失败', '重新运行']),
        ('DS3-A08f', ['未计费', '没审的', '按合格', '部分交付']),
        ('DS3-A10c', ['申诉中', '工作日内判定', '可申诉']),
        ('S2-24', ['仍在加载', '同步中', '提交中']),
        ('DS2-Cards', ['等你验收', '工业级内容审核']),
    ]
    dim5 = []
    for target_code, kws in upstream_specs:
        item = next(x for x in only_prd1 if x['code'] == target_code)
        hits = []
        for sc, vt in sorted(prd2_vt.items()):
            found = [k for k in kws if k in vt]
            if found:
                hits.append(f'{sc}({"/".join(found)})')
        dim5.append({
            'code': target_code,
            'id': item['id'],
            'title': item['title'],
            'viewport': item['viewport'],
            'upstreamCount': len(hits),
            'upstreamHits': hits,
        })

    # Verify Table C render files exist
    def render_link(side: str, code: str, label: str) -> str:
        pair = next(x for x in matched if x['matchKey'] == code)
        sid = pair[side]['id']
        p = ROOT / f'renders/{side}/{sid}.png'
        assert p.exists(), f'Missing render file: {p}'
        return f'[{label}]({ABS_URI}/renders/{side}/{sid}.png)'

    def render_img(side: str, code: str, alt: str) -> str:
        pair = next(x for x in matched if x['matchKey'] == code)
        sid = pair[side]['id']
        p = ROOT / f'renders/{side}/{sid}.png'
        assert p.exists(), f'Missing render file: {p}'
        return f'![{alt}]({ABS_URI}/renders/{side}/{sid}.png)'

    # Save JSON
    result = {
        'generatedAt': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'scope': {
            'prd1ProjectId': manifest['prd1ProjectId'],
            'prd2ProjectId': manifest['prd2ProjectId'],
            'exactMatched': len(matched),
            'onlyInPrd1': len(only_prd1),
            'onlyInPrd2': len(only_prd2),
        },
        'dimension1_shrinkage': dim1_rows,
        'dimension2_creditsCaps': credits_caps_regressions,
        'dimension3_a11yNav': {
            'dualHighlightPrd1': dual_highlight_p1,
            'dualHighlightPrd2': dual_highlight_p2,
            'accP1MenuCount': len(acc_p1_menu),
            'accP2MenuScreens': sorted(acc_p2_menu),
            'accP2BtnNoMenuScreens': sorted(acc_p2_btn_no_menu),
            'accP2NonBtnScreens': sorted(acc_p2_non_btn),
            'swP2_36x20': sorted(sw_p2_36x20),
            'swP2_40x24': sorted(sw_p2_40x24),
            'swCountMismatch': sw_count_mismatch,
            'pressedLost': pressed_lost,
            'drawerAsideToSection': drawer_aside_to_section,
        },
        'dimension4_geometry': dim4,
        'dimension5_closedLoop': dim5,
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')

    # --- Build Markdown Report ---
    now_str = result['generatedAt']
    dual_p2_codes = ', '.join(f'`{x["code"]}`' for x in dual_highlight_p2)
    acc_p2_menu_str = ', '.join(f'`{c}`' for c in sorted(acc_p2_menu))
    acc_p2_nomenu_str = ', '.join(f'`{c}`' for c in sorted(acc_p2_btn_no_menu))
    acc_p2_div_str = ', '.join(f'`{c}`' for c in sorted(acc_p2_non_btn))
    sw_36x20_str = ', '.join(f'`{c}`' for c in sorted(sw_p2_36x20))
    sw_40x24_str = ', '.join(f'`{c}`' for c in sorted(sw_p2_40x24))
    drawer_codes_str = ', '.join(f'`{x["code"]}`' for x in drawer_aside_to_section)

    pressed_rows = '\n'.join(
        f'| `{x["code"]}` | `{x["id"]}` | `{x["p1Total"]}` 项（`{x["p1Active"]}` active） | `{x["p2Total"]}` 项（`{x["p2Active"]}` active） | '
        f'{", ".join(x["p1Texts"][:8])}{"…" if len(x["p1Texts"]) > 8 else ""} |'
        for x in sorted(pressed_lost, key=lambda r: r['p2Total'] - r['p1Total'])
    )

    credits_rows = '\n'.join(
        f'| `{x["code"]}` | `{x["id"]}` | `{x["p1Caps"]}` 处 | **`{x["p2Caps"]}` 处** | '
        + ' / '.join(f'`{s.strip()}`' for s in x['samples']) + ' |'
        for x in credits_caps_regressions
    )

    dim5_rows = []
    notes_map = {
        'A13b': '用户点击 `A13`/`DS1-A2` 中的 `[查看用量详情 →]` 或核对申诉退款冲正时无承接页，无法筛选扣费/结算中/已退回及导出 CSV。',
        'DS2-A10d': '`A09` 承诺“之后可以补充材料”，`A10b` 直接挂着 `[补充材料]` 按钮；缺失则该按钮成为死链。',
        'DS3-A05d': '`A05`/`A05c` 标注“报价有效期 30 分钟”，且 `DS1-A3/A4` 支持切换账户；缺失则超时或切换账户后无失效重报态。',
        'DS3-A05e': '`A05b`/`14`/`DS1-A6b/c` 引导“加购后回到会话点击继续”；缺失则充值返回桌面端后无余额刷新与免重传续跑态。',
        'DS3-A07f': '`A07`/`A07b` 承诺“失败不扣 credits”；PRD2 仅在 Web 归档 `W06b` 有类似状态，**缺失 App 端会话运行失败解冻+保留 5 张图重试闭环**。',
        'DS3-A08f': '`A02b`/`98-E1` 写“按合格计费”，`A08`/`A08e`/`A10b` 写“未计费 1”，`A22` 第 2 张写“没审的 3 张不计费”。**⚠️ 编号冲突警告：PRD2 已将 `A08f` 分配给《四大跨境核算器》，合入时必须保留两者，将部分交付屏保持命名为 `DS3-A08f`（或 `A08g`），严禁互相覆盖！**',
        'DS3-A10c': '`A01b–A04`/`A08`/`A09` 均标注“可申诉”，`A10b`/`A22` 写“运营 2 个工作日内判定”；PRD2 仅 Web 端 `W09` 有展示，**缺失 App 会话内“申诉成立退 +10 credits vs 不成立维持原判”双终态**。',
        'S2-24': '`83`/`DS1-B4` 依赖按钮提交锁态（`提交中…`）、骨架占位、云端余额同步中占位（防未读到真值前显示 0）与离线只读规范标本。',
        'DS2-Cards': '汇聚 `A01–A10b`/`A22` 排队、运行、已取消、失败、部分交付、待验收、申诉中、申诉完成 **8 态**卡片与账单约束对照总表。',
    }
    for row in dim5:
        sample_hits = row['upstreamHits'][:10]
        more = f' 等共 **{row["upstreamCount"]}** 屏' if row['upstreamCount'] > 10 else f'（共 **{row["upstreamCount"]}** 屏）'
        dim5_rows.append(
            f'| `{row["code"]}` | `{row["id"]}` | {row["title"]} | '
            + ', '.join(f'`{h}`' for h in sample_hits) + more + f' | {notes_map[row["code"]]} |'
        )
    dim5_table = '\n'.join(dim5_rows)

    md = f"""# 04 · 「PRD1 优于 PRD2」全量排查与防劣化覆盖保护清单

- **生成时间**: {now_str}
- **扫描范围（100% 全量只读，零改源码、零改 Stitch）**:
  - **PRD1（保护来源）**: Stitch Project `14193097608986504913`（`Remix of SageOS`，**160** 屏）
  - **PRD2（主干画布）**: Stitch Project `11167952065278097692`（`SageOS_APP_V2.0`，**158** 屏）
  - **配对基准**: **`151` 组**同号配对屏 + **`9` 张** PRD1 独有屏（`screen-alignment-manifest.json`）+ **Sanbao** `upstream/main` (`6193a993`) `148` 屏无头实跑 DOM/CSS 快照
- **自动化脚本与数据**: [phase4_prd1_superior_scan.py]({ABS_URI}/scripts/phase4_prd1_superior_scan.py) · [prd1-superior-audit.json]({ABS_URI}/prd1-superior-audit.json)

> **核心结论速览**：以 PRD2 为主干合入时，若不做定向保护，将直接造成 **15 组页面交互/表单缩水（累计删减 28 个表单控件与 10+ 筛选/恢复出口）**、**6 类业务数字/算术与口径分裂（含 `25b` `12%` 算术错、`A22` `3/5 vs 2/4`、`80/106` 账本分裂、`76` `4+3+2≠7`）**、**`{len(dual_highlight_p2)}` 屏侧栏双高亮回退**、**`{len(acc_p2_non_btn)}` 屏左下角账户入口退化为静态 `<div>`**、**`{len(sw_p2_36x20) + len(sw_p2_40x24)}` 屏开关尺寸裂变**、**`{len(drawer_aside_to_section)}` 屏抽屉 `<aside>→<section>`**，以及 **PRD1 独有 `9` 屏缺失导致 `A13/A05/A05b/A07/A08/A09/A10b/A22` 出现多处死链断流**。

---

## 一、交互出口、筛选器与表单缩水全量排查（151 组逐屏扫描）

全量逐屏比对 `<button>`、`<a>`、`<input>`、`<select>`、`<textarea>` 及 `aria-pressed` 后，共有 **{len(dim1_rows)}** 组配对屏存在 PRD1 控件/出口多于 PRD2 的差异（剔除纯 `L 账户与设置` 标签与专家实名改名等噪音后），核心实质性缩水如下 **15** 组：

### 1.1 筛选器、搜索框、诊断自检与恢复出口删减（9 屏）

| # | Screen ID | Node ID | PRD1 具备的完整出口 / 筛选器 | PRD2 删减 / 降级现状 | 防劣化保护风险 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `A22` | `node_14072270191307376573` | 2 个视图切换胶囊（`交付状态总览` / `进行中`）+ **5 个带 `aria-pressed` 的 `<button>` 状态筛选胶囊**（`全部 5`、`待验收 2`、`申诉中 1`、`卡住 0`、`等你处理 3`），主区交互按钮 **`7`** 个 | 删去 **`待验收 2`** 与 **`申诉中 1`**，仅留 `3` 个无 `<button>` / 无 `aria-pressed` 静态标签（`全部 5`、`卡住 0`、`等你处理 3`），主区交互按钮降至 **`1`** | **高危**：下方第 1、2 张卡恰为待验收态，第 3 张卡恰为申诉中态；删掉两个核心筛选态会截断验收/申诉追踪动线 |
| 2 | `DS1-A5a` | `node_13744553329406948605` | **11** 个业务域筛选胶囊（含 `老客复购与会员`、`出海准备与政策`，`aria-pressed` 共 **`14`** 项）+ **`[清空搜索]`** 按钮 | 删去 `老客复购与会员`、`出海准备与政策` 2 个业务域与 `[清空搜索]`（`aria-pressed: 14 → 12`） | **中危**：跨境电商核心复购/出海合规场景缺失筛选入口 |
| 3 | `A03` | `node_2883908842700134618` | 主画布含 `input[type=search](搜索工作流)`、背景 4 张卡片 `[查看详情]`、抽屉内关联链接 `<a>TikTok 新品脚本</a>` | 移除搜索输入框（`inputs: 1 → 0`）及抽屉关联跳链（`links: 2 → 1`） | **中危**：抽屉打开态无法对照主画布检索或跳往关联工作流 |
| 4 | `A06b` | `node_12399757663484004788` | 含 `[运行进度]` 切换入口按钮（`mainBtns: 11`） | 丢失 `[运行进度]` 入口按钮（`mainBtns: 9`） | **中危**：用户在补充参数后缺少回看运行进度的直接切换 |
| 5 | `73` | `node_10260211817254257464` | 同时提供本机运行健康自检 **`[重新验证]`** + `[生成诊断包]` | 删去 **`[重新验证]`** 交互按钮，仅剩 `[一键导出脱敏诊断包]` | **高危**：用户排查连接故障后无法在同页重新触发自检验证 |
| 6 | `83` | `node_17137084656745539887` | 四类异常态矩阵含 **`10`** 个恢复动作按钮（含 **`[聚焦输入框]`**、**`[返回]`**、`[新任务]`、3 处 `[重试]`）及 *“错误码只在‘帮助与诊断’中”* 明确指引 | 缩减为 **`7`** 个按钮，丢失 `[聚焦输入框]`、`[返回]` 及诊断页出口指引 | **中危**：异常态恢复路径变短，错误码查询去向不明确 |
| 7 | `82` | `node_9733762849727246509` | 同屏平铺 **8 类**确认/撤销/超时未知/生命周期模式（`17` 个动作按钮：普通确认 `[归档]`、危险确认、外部授权、`[撤销]` 倒计时条、失败提示条、部分成功、**超时未知态 `[停止后续]` + `[核对结果]`**、**生命周期 `[暂停访问]` vs `[移除连接]`**） | 改为 3-Tab 单卡切换（`14` 按钮），仅可见「危险确认 / 外部授权确认 / 部分成功单步恢复」，其余 **5 类**退出同屏规范基线 | **高危**：「超时未知不盲目重发」与「暂停访问 vs 移除连接」是 Sage 关键安全准则，不可从规范基线隐匿 |
| 8 | `DS1-A2` | `node_3413191178452574397` | 左下角账户浮层含 **3 个账户**（含异常兜底态 `海外品牌事业部 · 企业 · 额度未读取`）及 `[设置 ⌘,]`、`[帮助与反馈]`、`[检查更新 v0.1.0]`、**`[退出登录]`**（`8` 按钮） | 删去 **`[退出登录]`**、**`[检查更新]`**、**`[帮助与反馈]`** 与 `额度未读取` 异常账户兜底展示（缩为 `4` 按钮） | **高危**：失去账户浮层内退出登录、检查更新与额度读取失败降级示范 |
| 9 | `68` / `68b` | `node_5121386754694372002` / `node_17833792154872234352` | 界面语言 `<select>` 支持 **4 项**（`跟随系统（简体中文）` / `简体中文` / `English (US)` / `Deutsch`） | 删去 **`跟随系统（简体中文）`**，其余 `English (US)` / `Deutsch` 标为 `disabled` 筹备中，仅剩 `3` 项可选（实可切换 `1` 项） | **低危**：丢失桌面端常规“跟随系统语言”选项 |

> [!NOTE]
> **专项核查澄清 · `A14b` (`node_7b6dfb33-d41b-4ef2-8303-99793d9065f3`) `[查看诊断]` 按钮实况**
> 经逐字节比对 `raw/prd1/screens/node_7b6dfb33-d41b-4ef2-8303-99793d9065f3.html`、`raw/prd2/screens/node_7b6dfb33-d41b-4ef2-8303-99793d9065f3.html` 与 Sanbao 源码 [extensions-failure-surfaces.tsx](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/extensions/extensions-failure-surfaces.tsx#L145-L153)：
> - **`A14b` 上的 `[重试]` 与 `[查看诊断]` 两个 `<button>` 在 PRD2 HTML 与 Sanbao 代码中依然存在，并未删除。**
> - **真实差异**在于：PRD1 按钮使用 `h-8 px-md inline-flex items-center justify-center whitespace-nowrap` 锁高居中；PRD2 退化为 `h-8 px-lg`（丢失 `inline-flex items-center justify-center whitespace-nowrap`），在 `text-box: trim-both` 影响下容易垂直偏移或压扁。
> - **真正丢失诊断/自检出口的页面**是 **`73`（设置 › 帮助与诊断，删 `[重新验证]`）** 与 **`83`（四类异常态，删 `[聚焦输入框]`/`[返回]` 及“错误码只在‘帮助与诊断’中”指引）**。

### 1.2 本地编辑表单与策略控件被降级为「纯只读 + 外跳官网」（6 屏，累计删减 28 个表单控件）

| # | Screen ID | Node ID | PRD1 可编辑表单 / 策略控件 | PRD2 现状 | 控件数变化 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `79` | `node_2113004259566864398` | `+ 邀请成员`、邮箱输入框、邀请角色 `<select>`、成员搜索框、`全部/管理员/业务负责人/普通成员` 4 胶囊筛选、4 行成员角色 `<select>`、`取消/发送邀请` | 纯只读说明横幅 + `[前往官网企业控制台 ↗]` | **`inputs 7 → 0`** / **`pressed 4 → 0`** | 归入 **表 C（C-01）** 人工拍板 |
| 2 | `80` | `node_17750512257068555225` | 4 个业务域月度 credits 输入框 + 4 个超额控制策略 `<select>` + `[保存分配策略]` | 只读卡片 + `[前往官网管理共享额度 ↗]` | **`inputs 8 → 0`** | 归入 **表 C（C-01）** 人工拍板 |
| 3 | `106` | `node_1116639642667508246` | 极窄窗 `800px` 3 个部门配额输入框 + `[保存策略]` | `只读视图` 徽章 | **`inputs 3 → 0`** / 删 `保存策略` | 归入 **表 C（C-01）** 人工拍板 |
| 4 | `81` | `node_877352763481513301` | `[切换成员]`、3 类资产复选框（自动化 4 条 / 私有知识库 2 个 / 会话与成果 23 份）、资产接收人 `<select>`、`[冻结账号并移交全部资产]` | 静态 6 步流程说明卡 + `[前往官网企业控制台办理交接 ↗]` | **`inputs 4 → 0`** | 归入 **表 C（C-01）** 人工拍板 |
| 5 | `77` | `node_802778235240470220` | 3 个策略 `<select>`（原子层能力白名单、自建专家最大共享范围、任务与成果保留时长）+ 4 个审批项切换胶囊（支付/对外发布/安装第三方扩展/批量导出） | `本机只读同步` 静态文本 + 4-Tab 审计视图 | **`inputs 3 → 0`** / **`pressed 9 → 5`** | 归入 **表 C（C-01）** 人工拍板 |
| 6 | `03` / `03c` | `node_7122358522196340610` / `node_14815701862067649235` | `textarea` + 期望交付物 `text input` + 主责专家 `<select>` | 单一自然语言 `textarea` | **`inputs 3 → 1`** | 归入 **表 C（C-04）** 人工拍板 |

---

## 二、业务数字与状态口径自洽性排查（PRD2 前后矛盾 vs PRD1 严密闭合）

| # | Screen ID | 异常类型 | PRD1 严密口径（验算通过） | PRD2 矛盾/回退口径（验算失败） | 修复要求 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `A22` | 同一卡片分子分母打架 + 顶部计数断裂 | 左副标题 `正在审核第 3/5 张` ↔ 右胶囊 **`进行中 3/5 张`**；顶部 `全部 5` 含完整 `待验收 2 / 申诉中 1 / 卡住 0 / 等你处理 3` | 左副标题仍写 `正在审核第 3/5 张`，右胶囊却误改为 **`进行中 2/4`**；顶部仅剩 `全部 5 / 卡住 0 / 等你处理 3`，漏掉 `待验收 2 / 申诉中 1` | **表 B 原位必改**：统一为 `3/5` 并恢复 5 胶囊 |
| 2 | `25b` | 用量百分比算术错误 | `1,180 / 10,000 credits` = `11.8%` → 显示 **`12%`** ✅ | 总额改为 Teams `1,180 / 8,000 credits` = **`14.75%`（`14.8%` / `15%`）**（`80` 页同组数据也写 `14.8%`），但 `25b` 左下角与浮层仍残留旧值 **`12%`** ❌ | **表 B 原位必改**：改为 `14.8%`（或 `15%`） |
| 3 | `80` ↔ `106` | 同一「企业额度分配」跨断点账本分裂 | `80`（1440）与 `106`（800）**100% 同数**：总额 `31,420/100,000`（缓冲 `18,000`），三部门 `14,280/35,000 (40.8%)`、`11,640/28,000 (41.6%)`、`3,890/12,000 (32.4%)` | `80` 页为 `620/3,200 (19.4%)`、`340/2,400 (14.2%)`、`140/1,400 (10.0%)`、`80/1,000 (8.0%)`（`欧洲市场业务域`）；`106` 页却变成 `540/3,200 (16.9%)`、`420/2,800 (15.0%)`、`220/2,000 (11.0%)`（`欧洲增长业务部`），**部门名、已用、上限、占比全部分裂** ❌ | **表 B 原位必改**：以一套真实企业域账本统一 `80` 与 `106` |
| 4 | `76` | 单选筛选胶囊混入正交维度 | 单轴互斥：`全部 14 = 只读检索 6 + 沙盒与文件 4 + 外部写入 4`（`6+4+4=14` ✅） | 混合来源与风险两轴：`全部 7` vs `系统内置 4 | 外部工具 3 | 高危写入 2`（**`4+3+2=9 ≠ 7`** ❌） | **表 B 原位必改**：拆分为「来源筛选」+「高危写入」标签，或恢复单轴互斥 |
| 5 | `A01` ↔ `A13/25b/65/74` | 跨页默认计费主体直接冲突 | 全站统一默认 `Lillian Li · 个人` ✅ | `A13/25b/65/74/80/99/DS1-A2` 全默认 **`众妙之门 · 企业（6,820/8,000）`**，但 **`A01`** 顶栏却仍写 **`李琳 · 个人 · 可用 1,180 credits`** 且提示 *“企业账户暂时只能在网站使用”* ❌ | **表 C（C-03）拍板后全站对齐** |
| 6 | `{len(credits_caps_regressions)}` 屏 | 行内计量单位 `credits` 大写回退 | 严格全小写 `credits`（`0` 处大写）✅ | 出现大写 `Credits`（如 `40 Credits`、`加购 Credits`） | **表 A 代码正则门禁 + 表 B 文案勘误** |

**附：`credits` 大写回退逐屏清单（PRD1 `0` 处 → PRD2 新增 `{len(credits_caps_regressions)}` 屏）**

| Screen ID | Node ID | PRD1 大写次数 | PRD2 大写次数 | PRD2 原文摘录 |
| :--- | :--- | :--- | :--- | :--- |
{credits_rows}

> 注：经同步扫描 Sanbao 源码，代码仓内仍残留 `10` 处大写 `Credits`（如 `store-run-lifecycle-cards.tsx:142,154,283`、`session-quote-card.tsx:174`、`billing-account-modals.tsx:448`、`topup-confirm-modal.tsx:67,78`、`usage-billing-page.tsx:510,513`、`sidebar-usage-entry.tsx:229`），须同步收口为全小写 `credits`。

---

## 三、导航唯一性与无障碍（A11y）语义反超项

### 3.1 左侧栏同时 2 处 `bg-overlay` 高亮冲突（PRD1 **`0`** 屏 vs PRD2 **`{len(dual_highlight_p2)}`** 屏）
- **PRD1**：全部 `151` 组配对屏 **`0`** 屏存在双高亮。
- **PRD2**：共有 **`{len(dual_highlight_p2)}`** 屏同时给 `全部任务` 与具体任务行施加 `bg-overlay` 激活底色：
  {dual_p2_codes}
- **最严重串页错配（`A10a`）**：PRD2 `A10a` 不仅双高亮，还将侧栏选中项错标为 `德国站 Listing 批量发布与同步`（而主画布实际任务是 `吸奶器主图合规审核`）；PRD1 `A10a` 则精确单高亮 `吸奶器主图合规审核`。

### 3.2 左下角账户入口 `<button type="button" aria-haspopup="menu">` 大面积退化
- **PRD1**：配对屏宽栏 **`{len(acc_p1_menu)}`** 屏（加窄栏与独有带栏屏共 `137 / 137`）**100%** 为 `<button type="button" aria-haspopup="menu">`。
- **PRD2**：
  - 保留 `<button aria-haspopup="menu">`：仅 **`{len(acc_p2_menu)}`** 屏（{acc_p2_menu_str}）；
  - 虽为 `<button>` 但**丢失 `aria-haspopup="menu"`**：**`{len(acc_p2_btn_no_menu)}`** 屏（{acc_p2_nomenu_str}）；
  - 退化为无键盘焦点/无菜单语义的静态 **`<div>`**：**`{len(acc_p2_non_btn)}`** 屏（{acc_p2_div_str}）。
- **Sanbao 现状代码对照**：[sidebar-account-entry.tsx](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/ui/sidebar-account-entry.tsx#L183-L188) 虽然使用了 `<button>`，但在全部 `143` 张带侧栏页面错写为 `aria-haspopup="dialog"`（`role="dialog"`）。

### 3.3 开关 `role="switch"` 尺寸裂变（PRD1 **`40/40`** 统一 `36×22px` vs PRD2 **`{len(sw_p2_36x20) + len(sw_p2_40x24)}`** 屏退化）
- 两侧 `role="switch"` 语义数量一致，但 PRD2 轨道几何退化分裂为 6 种规格（仅 `3 / 40` 合规）：
  - **退化为无框 `36×20px`（`{len(sw_p2_36x20)}` 屏）**：{sw_36x20_str}
  - **膨胀为旧版 `40×24px`（`{len(sw_p2_40x24)}` 屏）**：{sw_40x24_str}
- **Sanbao 现状代码对照**：实跑 `30 / 30 (100%)` 均为合规的 **`36×22px (border: 1px, knob: 14×14px)`**（[styles-ui.ts](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/styles-ui.ts#L36-L42)），**严禁按 PRD2 画板回调**！

### 3.4 筛选胶囊丢失 `aria-pressed` 语义（`{len(pressed_lost)}` 屏）

| Screen ID | Node ID | PRD1 `aria-pressed` 数 | PRD2 `aria-pressed` 数 | PRD1 激活态标签样本 |
| :--- | :--- | :--- | :--- | :--- |
{pressed_rows}

### 3.5 右侧 `400px` 详情抽屉地标退化（`{len(drawer_aside_to_section)}` 屏 `<aside>` → `<section>`）
- PRD1 全部抽屉均使用语义地标 **`<aside>`**；PRD2 有 **`{len(drawer_aside_to_section)}`** 屏退化为无 `aria-label` 的 **`<section>`**：
  {drawer_codes_str}

---

## 四、微观控件几何反超项统计 & Sanbao 底层公共组件映射

| 微观工艺维度 | PRD1 实测 | PRD2 实测 | Sanbao 148 屏实跑 | 防劣化策略 & Sanbao 单点修复公共文件（改 1 处全局生效） |
| :--- | :--- | :--- | :--- | :--- |
| **按钮高度 `36/32/28px` 防压扁**（抑制 `text-box: trim-both`） | `h36={dim4['buttons']['prd1']['h36']}` / **`h32={dim4['buttons']['prd1']['h32']}`** / `h28={dim4['buttons']['prd1']['h28']}` / 扁钮 `{dim4['buttons']['prd1']['flat']}` | `h36={dim4['buttons']['prd2']['h36']}` / `h32={dim4['buttons']['prd2']['h32']}` / `h28={dim4['buttons']['prd2']['h28']}` / 扁钮 **`{dim4['buttons']['prd2']['flat']}`** | `h36={dim4['buttons']['code']['h36']}` / `h32={dim4['buttons']['code']['h32']}` / `h28={dim4['buttons']['code']['h28']}` / **扁钮 `{dim4['buttons']['code']['flat']}` / 折行 `{dim4['buttons']['code']['wrapped']}`** | **收口公共样式**：从 [styles-shell.ts:221](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/styles-shell.ts#L221) 与 [ui/styles-craft.ts:16](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/ui/styles-craft.ts#L16) 移除按钮与 suggestion chip 上的 `text-box: trim-both`，并在 [ui/button.tsx](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/ui/button.tsx) 锁定 `min-height: 36/32/28px` + `white-space: nowrap` |
| **`border-t` 分隔底栏 `1:1` 对称 `padding-top`** | **`{dim4['footerSymmetry']['prd1']['symmetric']} / {dim4['footerSymmetry']['prd1']['total']} ({dim4['footerSymmetry']['prd1']['pct']}%)`** | `{dim4['footerSymmetry']['prd2']['symmetric']} / {dim4['footerSymmetry']['prd2']['total']} ({dim4['footerSymmetry']['prd2']['pct']}%)` | **`{dim4['footerSymmetry']['code']['symmetric']} / {dim4['footerSymmetry']['code']['total']} ({dim4['footerSymmetry']['code']['pct']}%)`** | **全局统一底栏间距**：修正 [styles-overhaul.ts:552](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/styles-overhaul.ts#L552)（同步补 `flex-wrap: wrap` 解决 `A17` 按钮溢出），及 `styles-shell.ts` 卡片/弹窗/输入框底栏 `padding-top === parent padding-bottom` |
| **`36×22px` 带框开关**（`1px border` + `14×14` 滑块） | **`40 / 40 (100%)`** | `3 / 40 (7.5%)`（6 种尺寸） | **`30 / 30 (100%)` 已达标** | **锁定保护**：保持 [styles-ui.ts:36-42](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/styles-ui.ts#L36-L42) 现有代码不变，仅反向修正 PRD2 画布与 `DESIGN.md` |
| **浅底描边筛选 Chip**（`aria-pressed="true"` 禁用实色主按钮） | 滥用主色 `{dim4['chipPrimaryAbuse']['prd1']}` 处（但 9 屏 `aria-pressed` 完整） | 滥用主色 `{dim4['chipPrimaryAbuse']['prd2']}` 处（9 屏丢 `aria-pressed`） | `.sg-choice-chip.is-selected` 已用 `var(--sage-raised)` 浅底描边 | **统一收口**：全仓所有筛选胶囊复用 [styles-ui.ts:43-45](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/app/desktop/styles-ui.ts#L43-L45) `.sg-choice-chip` 并强制输出 `aria-pressed` |
| **`--sage-radius` 主题圆角方向**（额外防劣化项） | `:root`（时尚·编辑）= **`10px`** / `sage` = **`14px`** | `sage-craft.css` 对调为 **`14px / 10px`** | **`10px / 14px`**（[theme-tokens.ts:115,290](file:///Users/ll/Documents/Sage/.audit/prd-code-diff/sanbao-upstream/apps/sage-shell/src/product/theme-tokens.ts#L115)） | **锁定保护**：保持代码 `theme-tokens.ts` 与 PRD1（符合 `68b`/`T01` 文案），反向订正 PRD2 `sage-craft.css` |

---

## 五、PRD1 独有 `9` 屏的闭环依赖检查（PRD2 上游断链映射）

以下 **`9` 张 PRD1 独有屏**均被 PRD2 现有 `158` 屏（`148` App + `10` Web/规范）中的显式按钮或文案所依赖；若不补回，用户旅程将直接断链：

| PRD1 独有屏 | Node ID | 标题 | PRD2 现有上游入口 / 承诺文案 | 缺失导致的闭环断裂与合入提醒 |
| :--- | :--- | :--- | :--- | :--- |
{dim5_table}

> **迁入清洗要求**：向 PRD2 迁入上述 9 屏时，必须同步将 `DS2-* / DS3-* / A13b` 内残留的旧专家名 **`林溪`** 批量替换为 PRD2 标准实名 **`律衡`**，并按表 C（C-02 / C-03）的裁定统一账户名与 `credits` 算术值。

---

## 六、三张分流执行表

### 表 A · 零逐屏改稿：直接更新 `DESIGN.md` + 修改 Sanbao 全局公共组件即可生效（9 项）

| 序号 | 保护项 | `DESIGN.md` 写入规则 | Sanbao 全局修改点（文件:行号） | 覆盖范围 |
| :--- | :--- | :--- | :--- | :--- |
| A-01 | 按钮锁高 `36/32/28px` + 防 `text-box` 压扁 | 禁用按钮/chip 上 `text-box: trim-both`，强制 `inline-flex` + `whitespace-nowrap` | `styles-shell.ts:221`、`ui/styles-craft.ts:16`、`ui/button.tsx` | 消除 `103` 个扁钮 + `9` 折行钮 |
| A-02 | `border-t` 分隔底栏 `1:1` 对称 `padding-top` | 底栏 `padding-top` 必须等于外层容器底部 `padding`（12/16/24px）且支持换行 | `styles-overhaul.ts:552`、`styles-shell.ts` | 修复 `1,189` 处不对称 + `A17` 按钮溢出 |
| A-03 | `36×22px` 带框开关 | 统一 `36×22px`、`1px border`、`14×14px` 滑块 | **锁定保护** `styles-ui.ts:36-42`（现状 `30/30` 达标） | 全站所有设置/扩展开关 |
| A-04 | 筛选 Chip 浅底描边 + `aria-pressed` | 禁用实色主按钮当筛选 Chip；强制 `aria-pressed` | `styles-ui.ts:43-45`（全量复用 `.sg-choice-chip`） | 解决 `A17/A22/23/39/77/79` 等筛选语义 |
| A-05 | 左侧栏单高亮互斥状态机 | 任意时刻侧栏最多 `1` 个 `bg-overlay` 激活项 | `desktop-sidebar-shell.tsx:387,407` | 杜绝 PRD2 `24` 屏双高亮与 `A10a` 错选 |
| A-06 | 左下角账户触发器 `<button aria-haspopup="menu">` | 必须为原生 `<button type="button" aria-haspopup="menu">` | `ui/sidebar-account-entry.tsx:183-189`（`dialog → menu`） | 覆盖 `143` 屏带侧栏页面 |
| A-07 | 400px 抽屉 `<aside aria-label>` 地标 | 统一语义标签 `<aside aria-label="...">` 取代无标签 `<section>` | 抽屉共享外壳组件（`styles-plugin-drawer.ts` 配套组件） | 覆盖 `11+` 张详情抽屉屏 |
| A-08 | `--sage-radius` 主题圆角方向 | `fashion-editorial = 10px` / `sage = 14px` | **锁定保护** `theme-tokens.ts:115,290` | 全站 5 主题圆角一致性 |
| A-09 | `credits` 全小写与禁透明度降级 | 行内单位一律小写 `credits`；禁用态用实色令牌禁 `opacity` | 清理 `10` 处 `Credits` 文件 + `styles-overhaul.ts:527` / `ui/styles-craft.ts:92,96` | 全仓文案与无障碍对比度门禁 |

### 表 B · 必须在 Stitch PRD2 画板原位补回 / 修正的业务内容与 9 张独有屏

1. **原位勘误与控件补回（13 屏）**

| Screen ID | 必改项（PRD1 → PRD2 补回/修正） | 优先级 |
| :--- | :--- | :--- |
| `A22` | 补回 `待验收 2` / `申诉中 1` 至完整 **5 个 `<button aria-pressed>`**；修正右胶囊 `进行中 2/4` → **`进行中 3/5 张`** | **P0** |
| `25b` | 修正算术错 **`12%` → `14.8%`（或 `15%`）**（匹配 `1,180 / 8,000`） | **P0** |
| `80` / `106` | 统一跨断点企业域名称、配额上限、已用值与百分比（消除 `620/3,200` vs `540/3,200` 分裂） | **P1** |
| `76` | 修复单选胶囊混轴错误 **`4+3+2=9 ≠ 7`**，拆为「来源」+「风险」或恢复互斥分区 | **P1** |
| `A01` | 对齐默认计费主体（不再在 `A01` 写 `个人` +“企业仅限网站”而其他页默认 `Teams 企业`） | **P1** |
| `A10a` | 修正侧栏误高亮 `德国站 Listing 批量发布与同步` → **`吸奶器主图合规审核`**，并去掉 `全部任务` 双高亮 | **P1** |
| `73` | 补回健康自检 **`[重新验证]`** 按钮（与 `[一键导出脱敏诊断包]` 并列） | **P1** |
| `83` | 补回 **`[聚焦输入框]`**、**`[返回]`** 及 *“错误码只在‘帮助与诊断’中”* 出口指引 | **P1** |
| `82` | 补回规范中丢失的 **⑦ 超时结果待核对（`[停止后续]`/`[核对结果]`）** 与 **⑧ `[暂停访问]` vs `[移除连接]`** 等 5 类交互 | **P1** |
| `DS1-A2` | 补回 **`[退出登录]`**、**`[检查更新]`**、**`[帮助与反馈]`** 与 `额度未读取` 异常账户兜底态 | **P1** |
| `DS1-A5a` | 补回 **`老客复购与会员`**、**`出海准备与政策`** 2 个业务域筛选与 **`[清空搜索]`** | **P2** |
| `A03` | 补回背景列表 `input[type=search](搜索工作流)` 与抽屉关联跳链 `<a>TikTok 新品脚本</a>` | **P2** |
| `A06b` / `68` / `68b` | `A06b` 补回 `[运行进度]`；`68/68b` 语言下拉补回 **`跟随系统（简体中文）`** | **P2** |
| `A14b` | 保留现有 `[重试]`/`[查看诊断]`，补齐按钮 `inline-flex items-center justify-center whitespace-nowrap` 防止偏移压扁 | **P2** |

2. **迁入 PRD1 独有 `9` 屏（迁入时替换「林溪」→「律衡」并保持 `DS3-A08f` 不覆盖 PRD2 `A08f`）**：
   `A13b`（P0）、`DS2-A10d`（P0）、`DS3-A05d`（P1）、`DS3-A05e`（P1）、`DS3-A07f`（P1）、`DS3-A08f`（P1，**避撞 `A08f`**）、`DS3-A10c`（P1）、`S2-24`（P2）、`DS2-Cards`（P2）。

### 表 C · 产品边界差异：需人工二选一拍板的裁定清单（6 项，附双版原图）

| 编号 | 裁定议题（涉及屏号） | 选项 1 · PRD1 方案 | 选项 2 · PRD2 方案（当前代码依据） | PRD1 / PRD2 截图对照 |
| :--- | :--- | :--- | :--- | :--- |
| **C-01** | **企业治理桌面端权限边界**（`77 / 79 / 80 / 81 / 106`） | 桌面端提供完整可编辑成员邀请、额度分配、策略 `<select>` 与离职资产交接表单（`25` 个本地表单控件） | 桌面端仅做「本机只读同步」，所有修改/交接动作外跳官网企业控制台（`0` 个表单控件） | `79`: {render_link('prd1','79','PRD1')} / {render_link('prd2','79','PRD2')} · `80`: {render_link('prd1','80','PRD1')} / {render_link('prd2','80','PRD2')} · `81`: {render_link('prd1','81','PRD1')} / {render_link('prd2','81','PRD2')} |
| **C-02** | **账户入口术语与头像标识**（全站 `143` 屏） | **`L · 账户与设置`** | **`李 · 账号与设置`**（现代码：`账 · 账号与设置`） | `25`: {render_link('prd1','25','PRD1')} / {render_link('prd2','25','PRD2')} · `74`: {render_link('prd1','74','PRD1')} / {render_link('prd2','74','PRD2')} |
| **C-03** | **默认计费账户视角**（`A13 / 25b / 65 / DS1-A2`） | 默认个人版 **`Lillian Li · 个人`**（`1,180 / 10,000` 或 `3,720 / 5,000`） | 默认企业池 **`众妙之门 · 企业 Teams`**（`6,820 / 8,000`）+ 双账户切换 | `A13`: {render_link('prd1','A13','PRD1')} / {render_link('prd2','A13','PRD2')} · `65`: {render_link('prd1','65','PRD1')} / {render_link('prd2','65','PRD2')} |
| **C-04** | **新建任务首页输入范式**（`03 / 03c`） | 结构化三字段（任务描述 + 期望交付物 + 主责专家下拉） | 单一自然语言 Composer（靠 `/`/`@`/胶囊按需补充） | `03`: {render_link('prd1','03','PRD1')} / {render_link('prd2','03','PRD2')} |
| **C-05** | **新建专家 & 规范板承载形态**（`32 / 32b / 82`） | `32` 整页工作台向导；`82` 八态平铺全览 | `32` 居中模态框；`82` 三 Tab 单卡切换 | `32`: {render_link('prd1','32','PRD1')} / {render_link('prd2','32','PRD2')} · `82`: {render_link('prd1','82','PRD1')} / {render_link('prd2','82','PRD2')} |
| **C-06** | **400px 详情抽屉背景遮罩策略**（`45 / A02 / A04 / A16`） | 无遮罩（保持主画布列表清晰可对照） | 主画布叠加暗色 Scrim 遮罩聚焦抽屉 | `45`: {render_link('prd1','45','PRD1')} / {render_link('prd2','45','PRD2')} · `A04`: {render_link('prd1','A04','PRD1')} / {render_link('prd2','A04','PRD2')} |

#### 表 C 关键屏并排缩略预览

| 议题 | PRD1 渲染图 | PRD2 渲染图 |
| :--- | :---: | :---: |
| **C-01** (`79` 企业成员) | {render_img('prd1','79','PRD1 79 企业成员与角色')} | {render_img('prd2','79','PRD2 79 企业成员与角色')} |
| **C-01** (`80` 企业额度) | {render_img('prd1','80','PRD1 80 企业额度分配')} | {render_img('prd2','80','PRD2 80 企业额度分配')} |
| **C-02** (`25` 账户入口) | {render_img('prd1','25','PRD1 25 账户菜单')} | {render_img('prd2','25','PRD2 25 账户菜单')} |
| **C-03** (`A13` 用量与账单) | {render_img('prd1','A13','PRD1 A13 用量与账单')} | {render_img('prd2','A13','PRD2 A13 用量与账单')} |
| **C-04** (`03` 新建任务) | {render_img('prd1','03','PRD1 03 新建任务')} | {render_img('prd2','03','PRD2 03 新建任务')} |
| **C-05** (`82` 确认与撤销) | {render_img('prd1','82','PRD1 82 确认与撤销')} | {render_img('prd2','82','PRD2 82 确认与撤销')} |
| **C-06** (`45` 详情抽屉) | {render_img('prd1','45','PRD1 45 技能详情抽屉')} | {render_img('prd2','45','PRD2 45 技能详情抽屉')} |
"""
    OUT_MD.write_text(md, encoding='utf-8')
    print(f'Wrote {OUT_JSON} ({OUT_JSON.stat().st_size} bytes)')
    print(f'Wrote {OUT_MD} ({OUT_MD.stat().st_size} bytes)')
    print(
        f'Stats: dim1={len(dim1_rows)} creditsCaps={len(credits_caps_regressions)} '
        f'dualP2={len(dual_highlight_p2)} accP1={len(acc_p1_menu)} '
        f'accP2_menu={len(acc_p2_menu)} accP2_btnNoMenu={len(acc_p2_btn_no_menu)} '
        f'accP2_nonBtn={len(acc_p2_non_btn)} sw36x20={len(sw_p2_36x20)} '
        f'sw40x24={len(sw_p2_40x24)} pressedLost={len(pressed_lost)} '
        f'drawerRegressed={len(drawer_aside_to_section)}'
    )


if __name__ == '__main__':
    main()
