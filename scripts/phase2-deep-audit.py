#!/usr/bin/env python3
"""
Phase 2 Deep DOM/CSS & Craft/Business-Rule Extractor across all 160 PRD1 + 158 PRD2 screens.
Reads local exported HTMLs, runs headless Chrome with cached Tailwind + local fonts,
and emits .audit/prd-code-diff/prd1-vs-prd2-deep-audit.json.
"""
import json
import re
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(".audit/prd-code-diff").resolve()
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TAILWIND_JS = (ROOT / "cache/tailwind-cdn.js").read_text(encoding="utf-8")
FONTS_DIR = ROOT / "sanbao-upstream/assets/fonts"
FONT_BYTES = {f.name: f.read_bytes() for f in FONTS_DIR.glob("*.woff2")}

FONT_CSS = """
@font-face { font-family: 'Manrope'; font-style: normal; font-weight: 200 800; font-display: swap; src: url('http://local.fonts/manrope-var.woff2') format('woff2'); }
@font-face { font-family: 'Space Grotesk'; font-style: normal; font-weight: 300 700; font-display: swap; src: url('http://local.fonts/space-grotesk-var.woff2') format('woff2'); }
@font-face { font-family: 'Atkinson Hyperlegible'; font-style: normal; font-weight: 400; font-display: swap; src: url('http://local.fonts/atkinson-hyperlegible-400.woff2') format('woff2'); }
@font-face { font-family: 'Atkinson Hyperlegible'; font-style: normal; font-weight: 700; font-display: swap; src: url('http://local.fonts/atkinson-hyperlegible-700.woff2') format('woff2'); }
@font-face { font-family: 'Geist'; font-style: normal; font-weight: 400 700; font-display: swap; src: url('http://local.fonts/geist-var.woff2') format('woff2'); }
@font-face { font-family: 'Cousine'; font-style: normal; font-weight: 400 700; font-display: swap; src: url('http://local.fonts/cousine-400.woff2') format('woff2'); }
@font-face { font-family: 'Noto Sans SC'; font-style: normal; font-weight: 100 900; font-display: swap; src: url('http://local.fonts/noto-sans-sc-600.woff2') format('woff2'); }
"""

GHOST_NAMES = ["林溪", "言觅", "周宁", "望舒", "青崖", "知微", "明澜", "苏合"]
BANNED_WORDS_RE = [
    ("MCP", r"\bMCP\b"),
    ("Provider", r"\bProvider\b"),
    ("Playbook", r"\bPlaybook\b"),
    ("Harness", r"\bHarness\b"),
    ("DSH", r"\bDSH\b"),
    ("Host", r"\bHost\b"),
    ("requestId", r"\brequestId\b"),
    ("connectionId", r"\bconnectionId\b"),
    ("Apify", r"\bApify\b"),
    ("BVS", r"\bBVS\b"),
    ("CVS", r"\bCVS\b"),
    ("SCN-", r"\bSCN-"),
    ("FLOW-", r"\bFLOW-"),
    ("/Users/", r"/Users/"),
]

DEEP_JS = """() => {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const body = document.body;
  const root = body.firstElementChild;
  const rootRect = root ? root.getBoundingClientRect() : null;

  // Sidebar
  const aside = document.querySelector('aside');
  const asideRect = aside ? aside.getBoundingClientRect() : null;
  let sidebar = null;
  if (aside && asideRect && asideRect.width > 0) {
    const asideBottom = asideRect.bottom;
    const allNavEls = Array.from(aside.querySelectorAll('a, button'));
    const navItems = [];
    const activeItems = [];
    let leftBorderBars = 0;
    let workflowRedDot = false;
    let accountEntry = null;

    for (const el of allNavEls) {
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      const cs = getComputedStyle(el);
      const cls = String(el.className || '');
      const txt = (el.innerText || '').replace(/\\s+/g, ' ').trim();
      const isBottom = r.top >= asideBottom - 80 && (txt.includes('设置') || txt.includes('账户') || txt.includes('账号'));
      if (isBottom) {
        const av = el.querySelector('span');
        accountEntry = {
          tag: el.tagName,
          type: el.getAttribute('type'),
          ariaHaspopup: el.getAttribute('aria-haspopup'),
          text: txt,
          avatar: av ? (av.innerText || '').trim() : null,
          height: Math.round(r.height),
        };
      } else {
        navItems.push(txt);
        const hasOverlayCls = /\\bbg-overlay\\b/.test(cls);
        if (hasOverlayCls) activeItems.push(txt);
        if (parseFloat(cs.borderLeftWidth) >= 2.5 && cs.borderLeftStyle !== 'none') leftBorderBars += 1;
        if (txt.startsWith('工作流')) {
          const dots = el.querySelectorAll('span, div');
          for (const d of dots) {
            const dr = d.getBoundingClientRect();
            const dcls = String(d.className || '');
            if (dr.width > 0 && dr.width <= 12 && (dcls.includes('bg-unread') || dcls.includes('bg-brand') || dcls.includes('bg-red'))) {
              workflowRedDot = true;
            }
          }
        }
      }
    }
    // Check group labels & order
    const groupLabels = Array.from(aside.querySelectorAll('div, p, span')).filter(el => {
      const t = (el.innerText || '').trim();
      return el.children.length === 0 && (t === '工作' || t === '资源' || t === '工作区');
    }).map(el => el.innerText.trim());

    sidebar = {
      width: Math.round(asideRect.width),
      height: Math.round(asideRect.height),
      navCount: navItems.length,
      navItems: navItems.slice(0, 18),
      activeItems,
      activeCount: activeItems.length,
      leftBorderBars,
      workflowRedDot,
      groupLabels,
      accountEntry,
    };
  }

  // Zone 0
  const zone0 = (() => {
    const ready = Array.from(document.querySelectorAll('span, button, div')).find(el => {
      const t = (el.innerText || '').replace(/\\s+/g, ' ').trim();
      const r = el.getBoundingClientRect();
      return t === '已就绪' && r.top < 80 && r.left > vw * 0.4 && r.height > 0 && r.height <= 36;
    });
    return !!ready;
  })();

  // Buttons audit (height buckets + true line wrapping via Range)
  const btnHeights = [];
  const wrappedBtns = [];
  const flatBtns = [];
  const primaryBtnBg = (() => {
    const b = Array.from(document.querySelectorAll('button')).find(x => /\\bbg-primary\\b/.test(String(x.className || '')));
    return b ? getComputedStyle(b).backgroundColor : null;
  })();

  for (const btn of document.querySelectorAll('button')) {
    const r = btn.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const cs = getComputedStyle(btn);
    const cls = String(btn.className || '');
    const txt = (btn.innerText || '').replace(/\\s+/g, ' ').trim();
    const h = Math.round(r.height);
    btnHeights.push({ txt: txt.slice(0, 28), h, w: Math.round(r.width), cls: cls.slice(0, 60) });
    if (txt && h <= 23 && r.width >= 36 && !aside?.contains(btn) && !cls.includes('rounded-full')) {
      flatBtns.push({ txt: txt.slice(0, 28), h, w: Math.round(r.width) });
    }
    // Check true text wrapping on leaf text nodes inside button
    if (txt && r.width >= 20 && h > 24) {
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
      if (multiline) wrappedBtns.push({ txt: txt.slice(0, 28), h, w: Math.round(r.width) });
    }
  }

  // border-t footer symmetry
  const footerChecks = [];
  for (const el of document.querySelectorAll('[class*="border-t"]')) {
    const cs = getComputedStyle(el);
    if (parseFloat(cs.borderTopWidth) < 0.5) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 180 || r.height === 0) continue;
    const parent = el.parentElement;
    if (!parent) continue;
    const pcs = getComputedStyle(parent);
    const pt = Math.round(parseFloat(cs.paddingTop));
    const pb = Math.round(parseFloat(cs.paddingBottom));
    const pPt = Math.round(parseFloat(pcs.paddingTop));
    const pPb = Math.round(parseFloat(pcs.paddingBottom));
    if (pPb > 0) {
      footerChecks.push({
        pt, pb, parentPt: pPt, parentPb: pPb,
        symmetric: pt === pPb,
        text: (el.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 32),
      });
    }
  }

  // Switches
  const switches = Array.from(document.querySelectorAll('[role="switch"]')).map(el => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const knob = el.querySelector('span');
    const kr = knob ? knob.getBoundingClientRect() : null;
    return {
      w: Math.round(r.width), h: Math.round(r.height),
      borderW: cs.borderTopWidth,
      knobW: kr ? Math.round(kr.width) : null,
      knobH: kr ? Math.round(kr.height) : null,
      checked: el.getAttribute('aria-checked'),
    };
  });

  // Pressed filter chips
  const chips = Array.from(document.querySelectorAll('[aria-pressed="true"]')).map(el => {
    const cs = getComputedStyle(el);
    return {
      text: (el.innerText || '').trim().slice(0, 24),
      bg: cs.backgroundColor,
      color: cs.color,
      border: cs.borderColor,
      usesPrimaryBg: !!primaryBtnBg && cs.backgroundColor === primaryBtnBg,
    };
  });

  // Right 400px drawer
  const drawerEl = Array.from(document.querySelectorAll('section, aside, div')).find(el => {
    const r = el.getBoundingClientRect();
    return r.width >= 385 && r.width <= 415 && r.height >= 700 && r.right >= vw - 4 && !aside?.contains(el);
  });
  const drawer = drawerEl ? (() => {
    const r = drawerEl.getBoundingClientRect();
    const cs = getComputedStyle(drawerEl);
    return {
      tag: drawerEl.tagName,
      w: Math.round(r.width),
      h: Math.round(r.height),
      radius: cs.borderRadius,
      shadow: cs.boxShadow,
      borderLeft: cs.borderLeftWidth,
    };
  })() : null;

  // Settings secondary nav
  const settingsNavBtns = Array.from(document.querySelectorAll('nav button, nav a')).filter(el => {
    const r = el.getBoundingClientRect();
    return r.width >= 150 && r.width <= 240 && r.left >= 240 && r.left <= 320 && r.height > 0;
  }).map(el => (el.innerText || '').replace(/\\s+/g, ' ').trim());

  // Tabular-nums check on numeric texts
  let numericWithoutTabular = 0;
  for (const el of document.querySelectorAll('span, td, dd, strong, small, p, div')) {
    if (el.children.length > 0) continue;
    const t = (el.innerText || '').trim();
    if (/^(?:[¥$]?[0-9,]+(?:\\.[0-9]+)?%?\\s*(?:credits|ms|s|分钟|小时|天|%|元)|v\\d+\\.\\d+)$/i.test(t)) {
      const cs = getComputedStyle(el);
      if (!cs.fontVariantNumeric.includes('tabular-nums')) numericWithoutTabular += 1;
    }
  }

  // Opacity disabled abuse & box-in-box
  let opacityDisabled = 0;
  let boxInBox = 0;
  let solidPrimarySpans = 0;
  for (const el of document.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const cs = getComputedStyle(el);
    const cls = String(el.className || '');
    if (parseFloat(cs.opacity) > 0 && parseFloat(cs.opacity) <= 0.65 && (el.hasAttribute('disabled') || /\\bopacity-(?:40|50)\\b/.test(cls))) {
      opacityDisabled += 1;
    }
    if (el.tagName === 'SPAN' && primaryBtnBg && cs.backgroundColor === primaryBtnBg && r.height <= 28 && !el.closest('button')) {
      solidPrimarySpans += 1;
    }
    if (/\\brounded-(?:card|xl|\\[14px\\])\\b/.test(cls) && parseFloat(cs.borderTopWidth) >= 1) {
      const pCard = el.parentElement ? el.parentElement.closest('[class*="rounded-card"], [class*="rounded-xl"], [class*="rounded-[14px]"]') : null;
      if (pCard && parseFloat(getComputedStyle(pCard).borderTopWidth) >= 1) boxInBox += 1;
    }
  }

  return {
    rootHeight: rootRect ? Math.round(rootRect.height) : null,
    scrollHeight: document.documentElement.scrollHeight,
    overflows900: rootRect ? Math.round(rootRect.height) > 905 : false,
    sidebar,
    zone0,
    btnCounts: {
      total: btnHeights.length,
      h36: btnHeights.filter(b => b.h >= 35 && b.h <= 37).length,
      h32: btnHeights.filter(b => b.h >= 31 && b.h <= 33).length,
      h28: btnHeights.filter(b => b.h >= 27 && b.h <= 29).length,
      flat: flatBtns.length,
      wrapped: wrappedBtns.length,
    },
    flatSample: flatBtns.slice(0, 8),
    wrappedSample: wrappedBtns.slice(0, 8),
    footerChecks,
    switches,
    chips,
    drawer,
    settingsNavCount: settingsNavBtns.length,
    settingsNavItems: settingsNavBtns,
    numericWithoutTabular,
    redlines: { opacityDisabled, boxInBox, solidPrimarySpans },
    visibleText: (body.innerText || '').trim(),
  };
}"""


def audit_project(page, proj_key: str):
    raw_dir = ROOT / "raw" / proj_key
    screens = json.loads((raw_dir / "screens.json").read_text(encoding="utf-8"))
    out = {}
    for idx, s in enumerate(screens, 1):
        sid = s["id"]
        w, h = int(s["width"]), int(s["height"])
        html = (raw_dir / "screens" / f"{sid}.html").read_text(encoding="utf-8")
        has_text_box_css = "text-box" in html
        inject = f"<style id='audit-fonts'>{FONT_CSS}</style>"
        html = html.replace("</head>", inject + "</head>", 1) if "</head>" in html else inject + html
        page.set_viewport_size({"width": w, "height": h})
        page.set_content(html, wait_until="load", timeout=15000)
        page.evaluate("() => document.fonts.ready")
        res = page.evaluate(DEEP_JS)
        vt = res["visibleText"]
        ghost_hits = [g for g in GHOST_NAMES if g in vt]
        banned_hits = [name for name, pat in BANNED_WORDS_RE if re.search(pat, vt)]
        credits_caps = len(re.findall(r"\bCredits\b", vt))
        credits_lower = len(re.findall(r"\bcredits\b", vt))
        del res["visibleText"]
        res.update({
            "id": sid,
            "title": s["title"],
            "declaredViewport": f"{w}x{h}",
            "hasTextBoxCss": has_text_box_css,
            "ghostHits": ghost_hits,
            "bannedHits": banned_hits,
            "creditsCaps": credits_caps,
            "creditsLower": credits_lower,
        })
        out[sid] = res
        if idx % 40 == 0 or idx == len(screens):
            print(f"[deep-{proj_key}] {idx}/{len(screens)}", flush=True)
    return out


def summarize(records):
    vals = list(records.values())
    acc_texts = Counter((r["sidebar"] or {}).get("accountEntry", {}).get("text") for r in vals if (r["sidebar"] or {}).get("accountEntry"))
    acc_avatars = Counter((r["sidebar"] or {}).get("accountEntry", {}).get("avatar") for r in vals if (r["sidebar"] or {}).get("accountEntry"))
    acc_tags = Counter(((r["sidebar"] or {}).get("accountEntry", {}).get("tag"), (r["sidebar"] or {}).get("accountEntry", {}).get("ariaHaspopup")) for r in vals if (r["sidebar"] or {}).get("accountEntry"))
    switch_sizes = Counter(f"{sw['w']}x{sw['h']}(b={sw['borderW']},k={sw['knobW']}x{sw['knobH']})" for r in vals for sw in r["switches"])
    drawer_shapes = Counter(f"{r['drawer']['tag']}:r={r['drawer']['radius']}:s={'none' if r['drawer']['shadow']=='none' else 'shadow'}" for r in vals if r["drawer"])
    return {
        "totalScreens": len(vals),
        "overflows900Count": sum(1 for r in vals if r["overflows900"]),
        "overflows900Titles": [r["title"] for r in vals if r["overflows900"]],
        "multiSidebarHighlights": [(r["title"], r["sidebar"]["activeItems"]) for r in vals if r["sidebar"] and r["sidebar"]["activeCount"] > 1],
        "leftBorderBarScreens": [r["title"] for r in vals if r["sidebar"] and r["sidebar"]["leftBorderBars"] > 0],
        "workflowRedDotScreens": [r["title"] for r in vals if r["sidebar"] and r["sidebar"]["workflowRedDot"]],
        "accountTexts": dict(acc_texts.most_common(10)),
        "accountAvatars": dict(acc_avatars),
        "accountTags": {str(k): v for k, v in acc_tags.items()},
        "zone0Count": sum(1 for r in vals if r["zone0"]),
        "btnH36Total": sum(r["btnCounts"]["h36"] for r in vals),
        "btnH32Total": sum(r["btnCounts"]["h32"] for r in vals),
        "btnH28Total": sum(r["btnCounts"]["h28"] for r in vals),
        "btnFlatTotal": sum(r["btnCounts"]["flat"] for r in vals),
        "btnWrappedTotal": sum(r["btnCounts"]["wrapped"] for r in vals),
        "flatSampleScreens": [(r["title"], r["flatSample"]) for r in vals if r["flatSample"]][:15],
        "wrappedSampleScreens": [(r["title"], r["wrappedSample"]) for r in vals if r["wrappedSample"]][:15],
        "footerTotal": sum(len(r["footerChecks"]) for r in vals),
        "footerAsymmetricCount": sum(1 for r in vals for f in r["footerChecks"] if not f["symmetric"]),
        "footerAsymmetricSamples": [(r["title"], [f for f in r["footerChecks"] if not f["symmetric"]]) for r in vals if any(not f["symmetric"] for f in r["footerChecks"])][:15],
        "switchSizes": dict(switch_sizes),
        "chipPrimaryAbuseCount": sum(1 for r in vals for c in r["chips"] if c["usesPrimaryBg"]),
        "chipPrimaryAbuseSamples": [(r["title"], [c["text"] for c in r["chips"] if c["usesPrimaryBg"]]) for r in vals if any(c["usesPrimaryBg"] for c in r["chips"])],
        "drawerShapes": dict(drawer_shapes),
        "settingsNavCounts": [(r["title"], r["settingsNavCount"], r["settingsNavItems"]) for r in vals if r["settingsNavCount"] > 0],
        "numericWithoutTabularTotal": sum(r["numericWithoutTabular"] for r in vals),
        "opacityDisabledTotal": sum(r["redlines"]["opacityDisabled"] for r in vals),
        "boxInBoxTotal": sum(r["redlines"]["boxInBox"] for r in vals),
        "solidPrimarySpansTotal": sum(r["redlines"]["solidPrimarySpans"] for r in vals),
        "ghostNameScreens": [(r["title"], r["ghostHits"]) for r in vals if r["ghostHits"]],
        "bannedWordScreens": [(r["title"], r["bannedHits"]) for r in vals if r["bannedHits"]],
        "creditsCapsTotal": sum(r["creditsCaps"] for r in vals),
        "creditsLowerTotal": sum(r["creditsLower"] for r in vals),
    }


def main():
    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_BIN, headless=True, args=["--disable-gpu"])
        context = browser.new_context(device_scale_factor=1)
        def handle_route(route):
            url = route.request.url
            if "cdn.tailwindcss.com" in url:
                route.fulfill(status=200, content_type="application/javascript", body=TAILWIND_JS)
            elif url.startswith("http://local.fonts/"):
                fname = urlparse(url).path.lstrip("/")
                data = FONT_BYTES.get(fname)
                route.fulfill(status=200, content_type="font/woff2", body=data) if data else route.abort()
            elif "fonts.googleapis.com" in url:
                route.fulfill(status=200, content_type="text/css", body=FONT_CSS)
            else:
                route.abort()
        context.route("**/*", handle_route)
        page = context.new_page()
        prd1 = audit_project(page, "prd1")
        prd2 = audit_project(page, "prd2")
        browser.close()

    report = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "durationSec": round(time.time() - t0, 1),
        "summary": {
            "prd1": summarize(prd1),
            "prd2": summarize(prd2),
        },
        "prd1": prd1,
        "prd2": prd2,
    }
    (ROOT / "prd1-vs-prd2-deep-audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PRD1 SUMMARY:", json.dumps(report["summary"]["prd1"], ensure_ascii=False, indent=2))
    print("PRD2 SUMMARY:", json.dumps(report["summary"]["prd2"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
