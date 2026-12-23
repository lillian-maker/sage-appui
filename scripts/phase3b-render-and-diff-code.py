#!/usr/bin/env python3
"""
Phase 3B: Live Render all 148 Stitch V2 screens from built Web Harness
(`sanbao-upstream/apps/sage-shell/dist/web-harness`), extract Computed CSS DOM snapshots,
run pixel diff + zone breakdown + heatmaps against PRD2 renders (`renders/prd2/`).
Strictly read-only on Sanbao source.
"""
import json
import mimetypes
import re
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
HARNESS_DIR = ROOT / 'sanbao-upstream/apps/sage-shell/dist/web-harness'
MAP_FILE = ROOT / 'phase3a-screen-mapping.json'
PRD2_RENDER_DIR = ROOT / 'renders/prd2'
PRD1_RENDER_DIR = ROOT / 'renders/prd1'
CODE_RENDER_DIR = ROOT / 'renders/code'
CODE_DOM_DIR = ROOT / 'dom/code'
DIFF_DIR = ROOT / 'diffs/code-vs-prd2'
CHROME_BIN = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

for d in (CODE_RENDER_DIR, CODE_DOM_DIR, DIFF_DIR):
    d.mkdir(parents=True, exist_ok=True)

NO_SIDEBAR_CODES = {'01', '01b', '02', '83'}
DETAIL_DRAWER_CODES = {
    'A01c', 'A02', 'A02b', 'A02c', 'A03', 'A04', '48b',
    'A16', 'A16b', 'A20c', 'A21', 'A21b', 'A18', '45',
    '98-E1', '98-E2', '98-E3', '98-E4',
}
SIDE_CHAT_DRAWER_CODES = {'A10a'}
DRAWER_CODES = DETAIL_DRAWER_CODES | SIDE_CHAT_DRAWER_CODES
MODAL_CODES = {'01b', '04', '26', '39b', '56', '65', '82', 'A09', 'DS1-A3', 'DS1-A4'}
SETTINGS_CODES = {
    '14', '68', '68b', '69', '70', '71', '72', '73', '74', '75', '76',
    '77', '78', '79', '80', '81', '99', 'A13', 'DS1-A2', 'DS1-A5b', 'DS1-A5c', 'DS1-B3a', 'DS1-B5',
}

GHOST_NAMES = ['林溪', '言觅', '周宁', '望舒', '青崖', '知微', '明澜', '苏合']
BANNED_PATTERNS = [
    ('MCP', re.compile(r'\bMCP\b')),
    ('Provider', re.compile(r'\bProvider\b')),
    ('Playbook', re.compile(r'\bPlaybook\b')),
    ('Harness', re.compile(r'\bHarness\b')),
    ('DSH', re.compile(r'\bDSH\b')),
    ('Apify', re.compile(r'\bApify\b')),
    ('BVS', re.compile(r'\bBVS\b')),
    ('CVS', re.compile(r'\bCVS\b')),
    ('requestId', re.compile(r'\brequestId\b')),
    ('connectionId', re.compile(r'\bconnectionId\b')),
    ('design_only', re.compile(r'\bdesign_only\b')),
    ('data_achieve', re.compile(r'\bdata_achieve\b')),
    ('/Users/', re.compile(r'/Users/')),
]

MIME_EXTRA = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.woff2': 'font/woff2',
    '.png': 'image/png',
    '.svg': 'image/svg+xml',
    '.json': 'application/json; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
}

# Preload harness binary/text files into memory for ultra-fast Playwright route handling
STATIC_CACHE = {}
for fp in HARNESS_DIR.rglob('*'):
    if fp.is_file():
        rel = '/' + fp.relative_to(HARNESS_DIR).as_posix()
        ext = fp.suffix.lower()
        ct = MIME_EXTRA.get(ext) or mimetypes.guess_type(fp.name)[0] or 'application/octet-stream'
        STATIC_CACHE[rel] = (ct, fp.read_bytes())

DOM_AUDIT_JS = """(code) => {
  const isVisible = (el) => {
    if (!el) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return false;
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  };
  const root = document.documentElement;
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const desktop = document.querySelector('.sage-desktop');

  // 1. Sidebar & AccountEntry
  const sb = Array.from(document.querySelectorAll('.product-sidebar')).find(isVisible) || null;
  let sidebar = null;
  if (sb) {
    const sr = sb.getBoundingClientRect();
    const rows = Array.from(sb.querySelectorAll('.sidebar-row')).filter(isVisible);
    const activeRows = rows.filter(el => el.classList.contains('active') || el.getAttribute('aria-current') === 'page')
      .map(el => (el.innerText || el.getAttribute('aria-label') || '').replace(/\\s+/g, ' ').trim());
    const acc = sb.querySelector('.account-row');
    let accountEntry = null;
    if (acc) {
      const ar = acc.getBoundingClientRect();
      const av = acc.querySelector('.avatar');
      accountEntry = {
        tag: acc.tagName,
        type: acc.getAttribute('type'),
        ariaHaspopup: acc.getAttribute('aria-haspopup'),
        text: (acc.innerText || '').replace(/\\s+/g, ' ').trim(),
        avatarText: av ? (av.innerText || '').trim() : null,
        height: Math.round(ar.height),
      };
    }
    const wfRow = rows.find(el => (el.getAttribute('aria-label') || el.innerText || '').includes('工作流'));
    const wfHasBadge = wfRow ? !!wfRow.querySelector('.sidebar-badge, .sidebar-attention-badge') : false;
    sidebar = {
      width: Math.round(sr.width),
      height: Math.round(sr.height),
      activeRows,
      activeCount: activeRows.length,
      wfHasBadge,
      accountEntry,
      navLabels: rows.map(el => (el.getAttribute('aria-label') || el.innerText || '').replace(/\\s+/g, ' ').trim()).slice(0, 16),
    };
  }

  // 2. Zone 0 placement: dedicated .shell-topline bar vs inline in PageHeader
  const topline = Array.from(document.querySelectorAll('.shell-topline')).find(isVisible) || null;
  const pageHeader = Array.from(document.querySelectorAll('.sg-page-header, .experts-header-block')).find(isVisible) || null;
  const bellBtn = Array.from(document.querySelectorAll('button[aria-label="通知中心"]')).find(isVisible) || null;
  const shellStatusBtn = Array.from(document.querySelectorAll('button.shell-status')).find(isVisible) || null;
  const zone0 = {
    hasToplineBar: !!topline,
    toplineHeight: topline ? Math.round(topline.getBoundingClientRect().height) : 0,
    toplineTop: topline ? Math.round(topline.getBoundingClientRect().top) : null,
    statusText: shellStatusBtn ? (shellStatusBtn.innerText || '').replace(/\\s+/g, ' ').trim() : null,
    statusInPageHeader: !!(pageHeader && shellStatusBtn && pageHeader.contains(shellStatusBtn)),
    bellInPageHeader: !!(pageHeader && bellBtn && pageHeader.contains(bellBtn)),
  };

  // 3. Buttons audit (exact heights & wrapping & flat/squashed <= 23px)
  const btnBuckets = { total: 0, h36: 0, h32: 0, h28: 0, flat: 0, other: 0, wrapped: 0 };
  const flatSamples = [];
  const hExamples = [];
  const wrappedSamples = [];
  for (const btn of document.querySelectorAll('.sage-desktop button:not([hidden])')) {
    if (!isVisible(btn)) continue;
    if (sb && sb.contains(btn)) continue;
    const r = btn.getBoundingClientRect();
    const h = Math.round(r.height);
    const w = Math.round(r.width);
    const txt = (btn.innerText || btn.getAttribute('aria-label') || '').replace(/\\s+/g, ' ').trim();
    const cls = String(btn.className || '');
    if (cls.includes('sg-switch') || btn.getAttribute('role') === 'switch') continue;
    btnBuckets.total += 1;
    if (h >= 35 && h <= 38) btnBuckets.h36 += 1;
    else if (h >= 31 && h <= 34) btnBuckets.h32 += 1;
    else if (h >= 27 && h <= 30) btnBuckets.h28 += 1;
    else if (txt && h <= 23 && w >= 32) {
      btnBuckets.flat += 1;
      if (flatSamples.length < 6) flatSamples.push({ txt: txt.slice(0, 26), h, w, cls: cls.slice(0, 48) });
    } else {
      btnBuckets.other += 1;
    }
    if (hExamples.length < 8 && txt) {
      hExamples.push({ txt: txt.slice(0, 22), h, cls: cls.slice(0, 32) });
    }
    if (txt && w >= 24 && h > 24) {
      const walker = document.createTreeWalker(btn, NodeFilter.SHOW_TEXT);
      let node;
      let multiline = false;
      while ((node = walker.nextNode())) {
        if (!node.nodeValue || !node.nodeValue.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        const rects = Array.from(range.getClientRects()).filter(rc => rc.width > 1 && rc.height > 1);
        const ys = new Set(rects.map(rc => Math.round(rc.top / 4)));
        if (ys.size > 1) { multiline = true; break; }
      }
      if (multiline) {
        btnBuckets.wrapped += 1;
        if (wrappedSamples.length < 5) wrappedSamples.push({ txt: txt.slice(0, 24), h, w });
      }
    }
  }

  // 4. Opacity on disabled / visible nodes & border-t footer symmetry
  const dimDisabled = [];
  const dimVisible = [];
  for (const el of document.querySelectorAll('.sage-desktop button, .sage-desktop [class*="superseded"], .sage-desktop [data-pending], .sage-desktop .review-finding')) {
    if (!isVisible(el)) continue;
    const op = parseFloat(getComputedStyle(el).opacity);
    if (op < 0.99) {
      const info = { cls: String(el.className || '').slice(0, 40), op: Number(op.toFixed(2)), disabled: !!el.disabled };
      if (el.disabled) dimDisabled.push(info);
      else if (dimVisible.length < 8) dimVisible.push(info);
    }
  }

  // border-t footer symmetry
  const footerChecks = [];
  for (const el of document.querySelectorAll('.sage-desktop *')) {
    if (!isVisible(el)) continue;
    const cs = getComputedStyle(el);
    if (parseFloat(cs.borderTopWidth) < 0.5 || cs.borderTopStyle === 'none') continue;
    const r = el.getBoundingClientRect();
    if (r.width < 180) continue;
    const p = el.parentElement;
    if (!p) continue;
    const pcs = getComputedStyle(p);
    const pPb = Math.round(parseFloat(pcs.paddingBottom));
    const pt = Math.round(parseFloat(cs.paddingTop));
    if (pPb > 0 && el.querySelector('button')) {
      footerChecks.push({
        pt,
        pb: Math.round(parseFloat(cs.paddingBottom)),
        parentPb: pPb,
        symmetric: pt === pPb,
        cls: String(el.className || '').slice(0, 36),
      });
    }
  }

  // 5. Switches & Drawer & Modal & Settings Nav & Theme tokens
  const switches = Array.from(document.querySelectorAll('.sage-desktop [role="switch"]')).filter(isVisible).map(el => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return `${Math.round(r.width)}x${Math.round(r.height)}(b=${Math.round(parseFloat(cs.borderTopWidth))})`;
  });

  const drawerSel = '.wf-detail-drawer, .plugin-drawer, .connector-drawer, .inbox-channels-drawer, .sage-side-chat-drawer';
  const drawerEl = Array.from(document.querySelectorAll(drawerSel)).find(isVisible) || null;
  let drawer = null;
  if (drawerEl) {
    const dr = drawerEl.getBoundingClientRect();
    const dcs = getComputedStyle(drawerEl);
    drawer = {
      tag: drawerEl.tagName,
      cls: String(drawerEl.className || '').slice(0, 48),
      w: Math.round(dr.width),
      h: Math.round(dr.height),
      radius: dcs.borderRadius,
      shadow: dcs.boxShadow,
    };
  }

  const modalCandidates = Array.from(document.querySelectorAll('.sg-dialog, .search-dialog, .knowledge-dialog, .automation-dialog, .ds1-modal-card, .task-templates-modal, .topup-confirm-modal, [role="dialog"], [role="alertdialog"]'))
    .filter(isVisible)
    .filter(el => !el.matches('.wf-detail-drawer, .plugin-drawer, .connector-drawer, .inbox-channels-drawer, .sage-side-chat-drawer, .composer-advanced-popover, .small-menu, .settings-nav-panel'));
  const modalEl = modalCandidates[0] || null;
  let modal = null;
  if (modalEl) {
    const mr = modalEl.getBoundingClientRect();
    const mcs = getComputedStyle(modalEl);
    modal = {
      cls: String(modalEl.className || '').slice(0, 48),
      w: Math.round(mr.width),
      h: Math.round(mr.height),
      radius: mcs.borderRadius,
    };
  }

  const settingsNav = Array.from(document.querySelectorAll('.settings-nav-slot')).find(isVisible);
  const settingsNavInfo = settingsNav ? {
    w: Math.round(settingsNav.getBoundingClientRect().width),
    items: Array.from(settingsNav.querySelectorAll('.settings-nav ul button')).map(b => (b.innerText || '').trim()),
  } : null;

  const htmlCs = getComputedStyle(root);
  const bodyCs = getComputedStyle(document.body);
  const rootEl = document.querySelector('#sage-desktop-root');
  // Hidden tech detail excluded from visible copy audit (matches M6 grand slam test)
  const hiddenNodes = [];
  if (rootEl) {
    for (const el of rootEl.querySelectorAll('[data-tech-detail="true"], .sage-tech-detail-flat')) {
      if (!el.matches('details:not([open])')) {
        hiddenNodes.push({ el, prev: el.style.display });
        el.style.display = 'none';
      }
    }
  }
  const visibleText = rootEl ? (rootEl.innerText || '') : '';
  for (const h of hiddenNodes) h.el.style.display = h.prev;

  return {
    vw, vh,
    scrollWidth: root.scrollWidth,
    clientWidth: root.clientWidth,
    scrollHeight: root.scrollHeight,
    rootStyle: root.getAttribute('data-sage-style'),
    rootMode: root.getAttribute('data-sage-theme-effective'),
    rootScale: root.getAttribute('data-sage-text-scale'),
    cssRadiusVar: htmlCs.getPropertyValue('--sage-radius').trim(),
    canvasBg: bodyCs.backgroundColor,
    sidebar,
    zone0,
    btnBuckets,
    flatSamples,
    hExamples,
    wrappedSamples,
    dimDisabled,
    dimVisible,
    footerChecks,
    switches,
    drawer,
    modal,
    settingsNav: settingsNavInfo,
    visibleText,
  };
}"""


def compute_diff_and_regions(prd2_png: Path, code_png: Path, heatmap_out: Path, code: str):
    if not prd2_png.exists():
        return {'error': f'missing prd2 png {prd2_png.name}'}
    im2 = Image.open(prd2_png).convert('RGB')
    imc = Image.open(code_png).convert('RGB')
    w2, h2 = im2.size
    wc, hc = imc.size
    mw, mh = min(w2, wc), min(h2, hc)

    a2 = np.asarray(im2, dtype=np.int16)[:mh, :mw, :]
    ac = np.asarray(imc, dtype=np.int16)[:mh, :mw, :]
    delta = np.abs(a2 - ac)
    max_ch = delta.max(axis=2)
    # Threshold 16/255 (~antialiased font tolerance similar to pixelmatch threshold 0.1)
    diff_mask = max_ch > 18
    total_px = mw * mh
    diff_px = int(diff_mask.sum())
    diff_pct = round(diff_px / total_px * 100.0, 3)

    # Region breakdown on shared (mw x mh)
    sb_w = 52 if mw <= 860 else 256
    no_sb = code in NO_SIDEBAR_CODES
    hdr_h = 68

    regions = {}
    def region_pct(y0, y1, x0, x1):
        sub = diff_mask[y0:y1, x0:x1]
        return round(float(sub.mean() * 100.0), 2) if sub.size else 0.0

    if not no_sb:
        regions['sidebar'] = region_pct(0, mh, 0, min(sb_w, mw))
        regions['header_zone0'] = region_pct(0, min(hdr_h, mh), min(sb_w, mw), mw)
        if code in DRAWER_CODES and mw >= 900:
            regions['drawer_400'] = region_pct(0, mh, mw - 400, mw)
            regions['main'] = region_pct(hdr_h, mh, sb_w, mw - 400)
        else:
            regions['main'] = region_pct(hdr_h, mh, sb_w, mw)
    else:
        regions['header_zone0'] = region_pct(0, hdr_h, 0, mw)
        regions['main'] = region_pct(hdr_h, mh, 0, mw)

    # Generate visual diff heatmap: blended grayscale base + bright magenta/red diff pixels
    gray = np.asarray(imc.convert('L'), dtype=np.uint8)[:mh, :mw]
    out = np.stack([gray, gray, gray], axis=2)
    out = (out * 0.35 + 255 * 0.65).astype(np.uint8)
    out[diff_mask] = [235, 35, 85]
    Image.fromarray(out).save(heatmap_out, optimize=True)

    return {
        'prd2Size': f'{w2}x{h2}',
        'codeSize': f'{wc}x{hc}',
        'comparedSize': f'{mw}x{mh}',
        'sizeMismatch': (w2 != wc or h2 != hc),
        'diffPixels': diff_px,
        'totalPixels': total_px,
        'diffPct': diff_pct,
        'regions': regions,
    }


def main():
    t0 = time.time()
    mapping = json.loads(MAP_FILE.read_text(encoding='utf-8'))['screens']
    results = []
    console_errors_total = 0
    page_errors_total = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_BIN,
            headless=True,
            args=['--disable-gpu', '--hide-scrollbars', '--no-sandbox'],
        )
        context = browser.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)

        def handle_route(route):
            url = route.request.url
            parsed = urlparse(url)
            if parsed.hostname == 'sage.harness.local':
                path = parsed.path or '/'
                if path == '/':
                    path = '/index.html'
                item = STATIC_CACHE.get(path)
                if item:
                    ct, body = item
                    route.fulfill(status=200, content_type=ct, body=body)
                    return
                route.fulfill(status=404, content_type='text/plain', body=f'missing {path}')
                return
            route.abort()

        context.route('**/*', handle_route)

        from urllib.parse import urlencode
        for idx, scr in enumerate(mapping, 1):
            code = scr['code']
            sid = scr['screenId']
            vp = scr['viewport']
            w, h = [int(x) for x in vp.split('x')]
            cur_errs = []
            cur_page_errs = []

            page = context.new_page()
            page.on('console', lambda msg: cur_errs.append(msg.text) if msg.type == 'error' else None)
            page.on('pageerror', lambda exc: cur_page_errs.append(str(exc)))
            try:
                page.set_viewport_size({'width': w, 'height': h})

                qs = urlencode({
                    'embedded': '1',
                    'hud': 'hidden',
                    'mode': 'fixture',
                    'scenario': scr['scenario'],
                    'page': scr['appPage'],
                    'theme': scr['theme'],
                    'colorMode': scr['colorMode'],
                    'scale': scr['scale'],
                })
                page.goto(f'http://sage.harness.local/?{qs}', wait_until='domcontentloaded')

                # Build readiness predicate matching Grand Slam matrix spec
                preds = [
                    'document.readyState === "complete"',
                    '(() => { const r = document.querySelector("#sage-desktop-root"); return r !== null && (r.innerText || "").trim().length > 0; })()',
                ]
                if code == '01':
                    preds.append('document.querySelector(".first-run-panel") !== null')
                elif code == '01b':
                    preds.append('document.querySelector("[data-startup-gate=\\"01b\\"]") !== null && document.querySelector("[role=\\"dialog\\"]") !== null')
                elif code == '02':
                    preds.append('document.querySelector(".onboarding-card") !== null')
                elif code == '83':
                    preds.append('document.querySelectorAll(".s83-matrix .state-panel").length >= 4')
                elif code == '55b':
                    preds.append('document.querySelector("[data-surface=\\"55b\\"]") !== null')
                else:
                    preds.append('document.querySelector(".product-sidebar") !== null')

                if code in DRAWER_CODES:
                    sel = '.wf-detail-drawer, .plugin-drawer, .connector-drawer, .inbox-channels-drawer' if code in DETAIL_DRAWER_CODES else '.sage-side-chat-drawer'
                    preds.append(
                        f'Array.from(document.querySelectorAll({json.dumps(sel)})).some((el) => {{ const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return cs.display !== "none" && cs.visibility !== "hidden" && r.width > 0 && r.height > 0; }})'
                    )
                if code in MODAL_CODES:
                    allowed = ['dialog', 'alertdialog'] if code == '82' else ['dialog']
                    sel = '.sg-dialog, .search-dialog, .knowledge-dialog, .automation-dialog, .ds1-modal-card, .task-templates-modal, .topup-confirm-modal, [role="dialog"], [role="alertdialog"]'
                    preds.append(
                        f'Array.from(document.querySelectorAll({json.dumps(sel)})).filter(el => !el.matches(".wf-detail-drawer, .plugin-drawer, .connector-drawer, .inbox-channels-drawer, .sage-side-chat-drawer, .composer-advanced-popover, .small-menu, .settings-nav-panel")).some((el) => {{ const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return {json.dumps(allowed)}.includes(el.getAttribute("role") || "") && cs.display !== "none" && cs.visibility !== "hidden" && r.width > 0 && r.height > 0; }})'
                    )
                if code == '21':
                    preds.append('document.querySelectorAll(\'[aria-label="协作流程图"] .orch-phase-pill\').length === 5')
                if code == '32':
                    preds.append('document.querySelector(\'nav[aria-label="七步向导进度"] [aria-current="step"]\') !== null')
                if code == '15b':
                    preds.append('document.querySelector(\'.product-sidebar [aria-label="全部任务"]\') !== null')
                if code in SETTINGS_CODES:
                    preds.append('document.querySelector(".settings-nav-slot") !== null')

                ready_ok = True
                try:
                    page.wait_for_function('() => (' + ' && '.join(preds) + ')', timeout=8000)
                except Exception:
                    ready_ok = False

                # Settle autodrive timers (e.g., 16c 3-step polling) + bounded fonts/animations settle
                page.wait_for_timeout(280 if scr['wiring'] else 100)
                page.evaluate("""() => Promise.race([
                  Promise.all([
                    document.fonts ? document.fonts.ready : Promise.resolve(),
                    Promise.all((document.getAnimations ? document.getAnimations({subtree: true}) : [])
                      .filter(a => a.effect && a.effect.getComputedTiming && a.effect.getComputedTiming().iterations !== Infinity)
                      .map(a => a.finished.catch(() => {}))),
                    new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))
                  ]),
                  new Promise(r => setTimeout(r, 800))
                ])""")

                code_png = CODE_RENDER_DIR / f'{sid}.png'
                page.screenshot(path=str(code_png), animations='disabled')
                dom = page.evaluate(DOM_AUDIT_JS, code)
            finally:
                page.close()

            vis_text = dom.pop('visibleText', '')
            ghosts = [g for g in GHOST_NAMES if g in vis_text]
            banned = [name for name, rx in BANNED_PATTERNS if rx.search(vis_text)]

            dom['code'] = code
            dom['screenId'] = sid
            dom['label'] = scr['label']
            dom['readyOk'] = ready_ok
            dom['consoleErrors'] = list(cur_errs)
            dom['pageErrors'] = list(cur_page_errs)
            dom['ghosts'] = ghosts
            dom['banned'] = banned
            dom['visibleTextLen'] = len(vis_text)
            console_errors_total += len(cur_errs)
            page_errors_total += len(cur_page_errs)

            (CODE_DOM_DIR / f'{sid}.json').write_text(json.dumps(dom, ensure_ascii=False, indent=2), encoding='utf-8')

            diff_info = compute_diff_and_regions(
                PRD2_RENDER_DIR / f'{sid}.png',
                code_png,
                DIFF_DIR / f'{sid}-diff.png',
                code,
            )

            results.append({
                'code': code,
                'screenId': sid,
                'label': scr['label'],
                'appPage': scr['appPage'],
                'scenario': scr['scenario'],
                'viewport': vp,
                'theme': scr['theme'],
                'colorMode': scr['colorMode'],
                'scale': scr['scale'],
                'readyOk': ready_ok,
                'consoleErrors': len(cur_errs),
                'pageErrors': len(cur_page_errs),
                'ghosts': ghosts,
                'banned': banned,
                'diff': diff_info,
                'domSummary': {
                    'scrollWidth': dom['scrollWidth'],
                    'clientWidth': dom['clientWidth'],
                    'scrollHeight': dom['scrollHeight'],
                    'sidebar': dom['sidebar'],
                    'zone0': dom['zone0'],
                    'btnBuckets': dom['btnBuckets'],
                    'flatSamples': dom['flatSamples'][:3],
                    'wrappedSamples': dom['wrappedSamples'][:3],
                    'dimDisabled': dom['dimDisabled'],
                    'dimVisible': dom['dimVisible'],
                    'footerChecks': dom['footerChecks'],
                    'switches': dom['switches'],
                    'drawer': dom['drawer'],
                    'modal': dom['modal'],
                    'settingsNavCount': len(dom['settingsNav']['items']) if dom['settingsNav'] else 0,
                    'cssRadiusVar': dom['cssRadiusVar'],
                    'canvasBg': dom['canvasBg'],
                },
            })
            if idx % 30 == 0 or idx == len(mapping):
                print(f'Rendered & diffed {idx}/{len(mapping)} screens in {time.time() - t0:.1f}s...', flush=True)

        browser.close()

    # Aggregate statistics
    diffs = [r['diff']['diffPct'] for r in results if 'diffPct' in r['diff']]
    btn_tot = Counter()
    switch_cnt = Counter()
    acc_labels = Counter()
    acc_avatars = Counter()
    acc_haspopup = Counter()
    zone0_topline = 0
    zone0_in_header = 0
    footer_tot = 0
    footer_sym = 0
    dim_disabled_screens = []
    dim_visible_screens = []
    ready_failed = []
    ghost_screens = []
    banned_screens = []
    overflow_x = []

    for r in results:
        ds = r['domSummary']
        for k, v in ds['btnBuckets'].items():
            btn_tot[k] += v
        for sw in ds['switches']:
            switch_cnt[sw] += 1
        sb = ds['sidebar']
        if sb and sb.get('accountEntry'):
            ae = sb['accountEntry']
            acc_labels['账户与设置' if '账户与设置' in ae['text'] else '账号与设置' if '账号与设置' in ae['text'] else ae['text'][:16]] += 1
            acc_avatars[ae.get('avatarText') or '?'] += 1
            acc_haspopup[str(ae.get('ariaHaspopup'))] += 1
        if ds['zone0'].get('hasToplineBar'):
            zone0_topline += 1
        if ds['zone0'].get('statusInPageHeader'):
            zone0_in_header += 1
        for fc in ds['footerChecks']:
            footer_tot += 1
            if fc['symmetric']:
                footer_sym += 1
        if ds['dimDisabled']:
            dim_disabled_screens.append((r['code'], ds['dimDisabled']))
        if ds['dimVisible']:
            dim_visible_screens.append((r['code'], ds['dimVisible']))
        if not r['readyOk']:
            ready_failed.append(r['code'])
        if r['ghosts']:
            ghost_screens.append((r['code'], r['ghosts']))
        if r['banned']:
            banned_screens.append((r['code'], r['banned']))
        if ds['scrollWidth'] > ds['clientWidth']:
            overflow_x.append((r['code'], ds['scrollWidth'], ds['clientWidth']))

    report = {
        'generatedAt': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'durationSec': round(time.time() - t0, 2),
        'totalScreens': len(results),
        'summary': {
            'readyOkCount': len(results) - len(ready_failed),
            'readyFailedCodes': ready_failed,
            'consoleErrorsTotal': console_errors_total,
            'pageErrorsTotal': page_errors_total,
            'meanDiffPct': round(sum(diffs) / len(diffs), 3) if diffs else 0,
            'medianDiffPct': round(sorted(diffs)[len(diffs) // 2], 3) if diffs else 0,
            'maxDiffPct': max(diffs) if diffs else 0,
            'minDiffPct': min(diffs) if diffs else 0,
            'diffBuckets': {
                'lt5': sum(1 for x in diffs if x < 5),
                '5to20': sum(1 for x in diffs if 5 <= x < 20),
                '20to40': sum(1 for x in diffs if 20 <= x < 40),
                'ge40': sum(1 for x in diffs if x >= 40),
            },
            'sizeMismatchCount': sum(1 for r in results if r['diff'].get('sizeMismatch')),
            'btnBucketsTotal': dict(btn_tot),
            'switchSizes': dict(switch_cnt),
            'accountLabels': dict(acc_labels),
            'accountAvatars': dict(acc_avatars),
            'accountHaspopup': dict(acc_haspopup),
            'zone0ToplineBarCount': zone0_topline,
            'zone0InlinePageHeaderCount': zone0_in_header,
            'footerTotal': footer_tot,
            'footerSymmetric': footer_sym,
            'dimDisabledScreens': dim_disabled_screens,
            'dimVisibleScreensCount': len(dim_visible_screens),
            'ghostScreens': ghost_screens,
            'bannedScreens': banned_screens,
            'overflowXScreens': overflow_x,
        },
        'screens': results,
    }
    out_json = ROOT / 'code-vs-prd2-diff.json'
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('\n=== PHASE 3B HARNESS SUMMARY ===')
    print(json.dumps(report['summary'], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
