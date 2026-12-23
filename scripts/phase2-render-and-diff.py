#!/usr/bin/env python3
"""
Phase 2: Deterministic Headless Chrome (Playwright) rendering, Computed CSS/DOM extraction,
and Pixel-Level + Regional Heatmap Diff between PRD1 (14193097608986504913) & PRD2 (11167952065278097692).
"""
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(".audit/prd-code-diff").resolve()
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TAILWIND_JS = (ROOT / "cache/tailwind-cdn.js").read_text(encoding="utf-8")
FONTS_DIR = ROOT / "sanbao-upstream/assets/fonts"

FONT_CSS = f"""
@font-face {{ font-family: 'Manrope'; font-style: normal; font-weight: 200 800; font-display: swap; src: url('http://local.fonts/manrope-var.woff2') format('woff2'); }}
@font-face {{ font-family: 'Space Grotesk'; font-style: normal; font-weight: 300 700; font-display: swap; src: url('http://local.fonts/space-grotesk-var.woff2') format('woff2'); }}
@font-face {{ font-family: 'Atkinson Hyperlegible'; font-style: normal; font-weight: 400; font-display: swap; src: url('http://local.fonts/atkinson-hyperlegible-400.woff2') format('woff2'); }}
@font-face {{ font-family: 'Atkinson Hyperlegible'; font-style: normal; font-weight: 700; font-display: swap; src: url('http://local.fonts/atkinson-hyperlegible-700.woff2') format('woff2'); }}
@font-face {{ font-family: 'Geist'; font-style: normal; font-weight: 400 700; font-display: swap; src: url('http://local.fonts/geist-var.woff2') format('woff2'); }}
@font-face {{ font-family: 'Cousine'; font-style: normal; font-weight: 400 700; font-display: swap; src: url('http://local.fonts/cousine-400.woff2') format('woff2'); }}
@font-face {{ font-family: 'Noto Sans SC'; font-style: normal; font-weight: 100 900; font-display: swap; src: url('http://local.fonts/noto-sans-sc-600.woff2') format('woff2'); }}
"""

FONT_BYTES = {
    f.name: f.read_bytes()
    for f in FONTS_DIR.glob("*.woff2")
}

FREEZE_ANIM_CSS = """
*, *::before, *::after {
  animation-duration: 0s !important;
  animation-delay: 0s !important;
  transition-duration: 0s !important;
  transition-delay: 0s !important;
  caret-color: transparent !important;
}
"""

BANNED_TERMS = [
    "MCP", "Provider", "Playbook", "Harness", "DSH", "Host",
    "requestId", "connectionId", "Apify", "BVS", "CVS", "SCN-", "FLOW-"
]

DOM_EXTRACT_JS = """() => {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const docEl = document.documentElement;
  const body = document.body;
  const rootDiv = body.firstElementChild;
  const rootRect = rootDiv ? rootDiv.getBoundingClientRect() : null;
  const bodyCs = getComputedStyle(body);
  const rootCs = rootDiv ? getComputedStyle(rootDiv) : null;

  // Sidebar detection
  const aside = document.querySelector('aside, nav[aria-label*="侧"], [class*="sidebar"]');
  const asideRect = aside ? aside.getBoundingClientRect() : null;
  const asideCs = aside ? getComputedStyle(aside) : null;

  let sidebarItems = [];
  let activeHighlights = [];
  let leftBorderBars = 0;
  let workflowHasRedDot = false;
  let accountEntry = null;

  if (aside) {
    const candidates = Array.from(aside.querySelectorAll('a, button, [role="button"], [role="menuitem"]'));
    for (const el of candidates) {
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      const cs = getComputedStyle(el);
      const txt = (el.innerText || '').replace(/\\s+/g, ' ').trim();
      const cls = String(el.className || '');
      if (txt && r.top < vh - 60) {
        sidebarItems.push({ text: txt, h: Math.round(r.height), bg: cs.backgroundColor, cls });
        const bg = cs.backgroundColor;
        const isHighlighted = cls.includes('bg-overlay') || cls.includes('active') || (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent' && bg !== asideCs.backgroundColor && !cls.includes('bg-surface') && !txt.includes('新任务'));
        if (isHighlighted && !txt.startsWith('新任务')) {
          activeHighlights.push({ text: txt, bg, cls });
        }
        if (parseFloat(cs.borderLeftWidth) >= 2.5 && cs.borderLeftStyle !== 'none') {
          leftBorderBars += 1;
        }
        if (txt.startsWith('工作流')) {
          const dot = el.querySelector('[class*="unread"], [class*="bg-red"], [class*="bg-brand"], .rounded-full');
          if (dot) {
            const dcs = getComputedStyle(dot);
            if (dot.getBoundingClientRect().width <= 12 && dcs.backgroundColor !== 'rgba(0, 0, 0, 0)') {
              workflowHasRedDot = true;
            }
          }
        }
      }
      if (r.bottom >= vh - 80 && (txt.includes('设置') || txt.includes('账户') || txt.includes('账号'))) {
        const avatarEl = el.querySelector('span, div');
        accountEntry = {
          tag: el.tagName,
          type: el.getAttribute('type'),
          ariaHaspopup: el.getAttribute('aria-haspopup'),
          text: txt,
          avatarText: avatarEl ? (avatarEl.innerText || '').trim().slice(0, 4) : null,
          height: Math.round(r.height),
        };
      }
    }
  }

  // Zone 0 check
  const allButtons = Array.from(document.querySelectorAll('button, [role="button"], a[class*="btn"], a[class*="button"]'));
  let zone0 = { present: false, readyText: false, hasBell: false, topbarHeight: null };
  const readyEl = Array.from(document.querySelectorAll('*')).find(el => {
    const t = (el.innerText || '').trim();
    const r = el.getBoundingClientRect();
    return (t === '已就绪' || t.startsWith('已就绪')) && r.top < 70 && r.left > vw * 0.5 && r.height > 0 && r.height < 45;
  });
  if (readyEl) {
    zone0.present = true;
    zone0.readyText = true;
    const hdr = readyEl.closest('header, [class*="header"], div[class*="border-b"]');
    if (hdr) {
      zone0.topbarHeight = Math.round(hdr.getBoundingClientRect().height);
      zone0.hasBell = !!hdr.querySelector('button[aria-label*="通知"], svg');
    }
  }

  // Button height & wrapping audit
  const buttonMetrics = [];
  let wrappedButtons = 0;
  let flattenedButtons = 0;
  for (const btn of document.querySelectorAll('button')) {
    const r = btn.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const cs = getComputedStyle(btn);
    const txt = (btn.innerText || '').replace(/\\s+/g, ' ').trim();
    const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.4;
    const isWrapped = txt.length > 0 && r.height > lh * 1.85 && !btn.className.includes('card') && r.width < 420;
    if (isWrapped) wrappedButtons += 1;
    const isFlat = txt.length > 0 && r.height > 0 && r.height <= 23 && !btn.closest('[class*="badge"]') && r.width >= 40;
    if (isFlat) flattenedButtons += 1;
    if (buttonMetrics.length < 40) {
      buttonMetrics.push({
        text: txt.slice(0, 32),
        w: Math.round(r.width * 10) / 10,
        h: Math.round(r.height * 10) / 10,
        fs: cs.fontSize,
        lh: cs.lineHeight,
        textBoxTrim: cs.textBoxTrim || cs.getPropertyValue('text-box-trim') || cs.getPropertyValue('text-box') || '',
        bg: cs.backgroundColor,
        radius: cs.borderRadius,
        whiteSpace: cs.whiteSpace,
        top: Math.round(r.top),
        left: Math.round(r.left),
      });
    }
  }

  // Footer border-t symmetry check
  const footerSymmetry = [];
  for (const el of document.querySelectorAll('[class*="border-t"]')) {
    const r = el.getBoundingClientRect();
    if (r.width < 160 || r.height === 0) continue;
    const cs = getComputedStyle(el);
    if (parseFloat(cs.borderTopWidth) === 0) continue;
    const parent = el.parentElement;
    if (!parent) continue;
    const pcs = getComputedStyle(parent);
    if (parseFloat(pcs.paddingBottom) > 0 || parseFloat(cs.paddingTop) > 0) {
      footerSymmetry.push({
        pt: cs.paddingTop,
        pb: cs.paddingBottom,
        parentPb: pcs.paddingBottom,
        parentPt: pcs.paddingTop,
        text: (el.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 40),
      });
    }
  }

  // Switches & filter chips
  const switches = Array.from(document.querySelectorAll('[role="switch"]')).map(el => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const knob = el.firstElementChild ? el.firstElementChild.getBoundingClientRect() : null;
    return { w: Math.round(r.width), h: Math.round(r.height), border: cs.borderWidth, knobW: knob ? Math.round(knob.width) : null, knobH: knob ? Math.round(knob.height) : null };
  });

  const pressedChips = Array.from(document.querySelectorAll('[aria-pressed="true"]')).map(el => {
    const cs = getComputedStyle(el);
    return { text: (el.innerText || '').trim().slice(0, 24), bg: cs.backgroundColor, color: cs.color, border: cs.borderColor };
  });

  // De-noising redlines: opacity disabled, box-in-box, solid primary badges, tabular-nums
  let opacityAbuse = 0;
  let boxInBox = 0;
  let solidPrimarySpanBadges = 0;
  let missingTabularNums = 0;

  const primaryBtnBg = (() => {
    const b = Array.from(document.querySelectorAll('button')).find(x => String(x.className || '').includes('bg-primary'));
    return b ? getComputedStyle(b).backgroundColor : null;
  })();

  for (const el of document.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const cs = getComputedStyle(el);
    const cls = String(el.className || '');
    if (parseFloat(cs.opacity) > 0 && parseFloat(cs.opacity) <= 0.65 && (el.hasAttribute('disabled') || cls.includes('opacity-'))) {
      opacityAbuse += 1;
    }
    if (el.tagName === 'SPAN' && primaryBtnBg && cs.backgroundColor === primaryBtnBg && r.height <= 28 && !el.closest('button')) {
      solidPrimarySpanBadges += 1;
    }
    if ((cls.includes('rounded-card') || cls.includes('rounded-xl') || cls.includes('rounded-[14px]')) && parseFloat(cs.borderTopWidth) >= 1) {
      const parentCard = el.parentElement ? el.parentElement.closest('[class*="rounded-card"], [class*="rounded-xl"], [class*="rounded-[14px]"]') : null;
      if (parentCard && parseFloat(getComputedStyle(parentCard).borderTopWidth) >= 1) {
        boxInBox += 1;
      }
    }
  }

  // Right 400px drawer & modal detection
  const drawer = Array.from(document.querySelectorAll('section, aside, div')).find(el => {
    const r = el.getBoundingClientRect();
    return r.width >= 380 && r.width <= 420 && r.height >= vh * 0.7 && r.right >= vw - 4;
  });
  const drawerInfo = drawer ? (() => {
    const r = drawer.getBoundingClientRect();
    const cs = getComputedStyle(drawer);
    return { tag: drawer.tagName, w: Math.round(r.width), h: Math.round(r.height), radius: cs.borderRadius, shadow: cs.boxShadow };
  })() : null;

  const h1 = document.querySelector('h1');
  const h1Cs = h1 ? getComputedStyle(h1) : null;
  const visibleText = (body.innerText || '').trim();

  return {
    viewport: { vw, vh, scrollW: docEl.scrollWidth, scrollH: docEl.scrollHeight, rootH: rootRect ? Math.round(rootRect.height) : null },
    tokens: {
      bodyBg: bodyCs.backgroundColor,
      bodyColor: bodyCs.color,
      bodyFont: bodyCs.fontFamily,
      bodyFs: bodyCs.fontSize,
      rootBg: rootCs ? rootCs.backgroundColor : null,
      h1Text: h1 ? (h1.innerText || '').trim().slice(0, 80) : null,
      h1Font: h1Cs ? h1Cs.fontFamily : null,
      h1Fs: h1Cs ? h1Cs.fontSize : null,
      sidebarBg: asideCs ? asideCs.backgroundColor : null,
      sidebarW: asideRect ? Math.round(asideRect.width) : null,
      primaryBtnBg,
    },
    sidebar: {
      itemCount: sidebarItems.length,
      items: sidebarItems.slice(0, 20),
      activeHighlights,
      leftBorderBars,
      workflowHasRedDot,
      accountEntry,
    },
    zone0,
    buttons: {
      total: buttonMetrics.length,
      wrappedButtons,
      flattenedButtons,
      sample: buttonMetrics,
    },
    footerSymmetry: footerSymmetry.slice(0, 10),
    switches,
    pressedChips,
    drawerInfo,
    redlines: { opacityAbuse, boxInBox, solidPrimarySpanBadges },
    visibleText,
  };
}"""


def render_project(page, proj_key: str):
    raw_dir = ROOT / "raw" / proj_key
    render_dir = ROOT / "renders" / proj_key
    dom_dir = ROOT / "dom" / proj_key
    render_dir.mkdir(parents=True, exist_ok=True)
    dom_dir.mkdir(parents=True, exist_ok=True)

    screens = json.loads((raw_dir / "screens.json").read_text(encoding="utf-8"))
    for idx, s in enumerate(screens, 1):
        sid = s["id"]
        w = int(s["width"])
        h = int(s["height"])
        png_path = render_dir / f"{sid}.png"
        dom_path = dom_dir / f"{sid}.json"
        if png_path.exists() and dom_path.exists() and png_path.stat().st_size > 1000:
            continue
        html_path = raw_dir / "screens" / f"{sid}.html"
        html = html_path.read_text(encoding="utf-8")
        # Inject font CSS & freeze animations right before </head>
        inject = f"<style id='audit-fonts'>{FONT_CSS}\n{FREEZE_ANIM_CSS}</style>"
        if "</head>" in html:
            html = html.replace("</head>", inject + "</head>", 1)
        else:
            html = inject + html

        page.set_viewport_size({"width": w, "height": h})
        page.set_content(html, wait_until="load", timeout=15000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(80)

        dom_data = page.evaluate(DOM_EXTRACT_JS)
        dom_data["id"] = sid
        dom_data["title"] = s["title"]
        dom_data["declaredViewport"] = {"width": w, "height": h}
        dom_path.write_text(json.dumps(dom_data, ensure_ascii=False, indent=2), encoding="utf-8")
        page.screenshot(path=str(png_path), full_page=False, animations="disabled")
        if idx % 25 == 0 or idx == len(screens):
            print(f"[{proj_key}] rendered {idx}/{len(screens)}", flush=True)


def compute_pixel_diff(img1_path: Path, img2_path: Path, diff_out: Path):
    im1 = Image.open(img1_path).convert("RGB")
    im2 = Image.open(img2_path).convert("RGB")
    w1, h1 = im1.size
    w2, h2 = im2.size
    w = min(w1, w2)
    h = min(h1, h2)
    a1 = np.asarray(im1)[:h, :w, :].astype(np.int16)
    a2 = np.asarray(im2)[:h, :w, :].astype(np.int16)
    delta = np.abs(a1 - a2)
    # Threshold > 10 per channel (anti-aliasing tolerant, catches any real color/layout shift)
    diff_mask = np.any(delta > 10, axis=2)
    diff_pixels = int(np.sum(diff_mask))
    total_pixels = int(w * h)
    diff_pct = round(100.0 * diff_pixels / total_pixels, 3) if total_pixels else 0.0

    # Regional breakdown
    def reg_pct(y0, y1, x0, x1):
        sub = diff_mask[y0:y1, x0:x1]
        tot = sub.size
        return round(100.0 * int(np.sum(sub)) / tot, 3) if tot > 0 else 0.0

    sidebar_w = 52 if w <= 860 else 256
    regions = {
        "sidebarPct": reg_pct(0, h, 0, min(sidebar_w, w)),
        "topbarPct": reg_pct(0, min(64, h), min(sidebar_w, w), w),
        "rightDrawerPct": reg_pct(0, h, max(0, w - 400), w),
        "bottomDockPct": reg_pct(max(0, h - 140), h, min(sidebar_w, w), w),
        "mainCanvasPct": reg_pct(min(64, h), max(64, h - 140), min(sidebar_w, w), max(sidebar_w, w - 400)),
    }

    # Generate high-visibility heatmap on PRD2 base
    gray = (0.299 * a2[:, :, 0] + 0.587 * a2[:, :, 1] + 0.114 * a2[:, :, 2]).astype(np.uint8)
    dim = (gray * 0.35 + 165).clip(0, 255).astype(np.uint8)
    heat = np.stack([dim, dim, dim], axis=2)
    heat[diff_mask] = [255, 28, 72]
    diff_out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(heat).save(diff_out)

    return {
        "prd1Size": f"{w1}x{h1}",
        "prd2Size": f"{w2}x{h2}",
        "comparedSize": f"{w}x{h}",
        "sizeMismatch": (w1 != w2 or h1 != h2),
        "diffPixels": diff_pixels,
        "totalPixels": total_pixels,
        "diffPercentage": diff_pct,
        "regions": regions,
    }


def main():
    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_BIN,
            headless=True,
            args=["--disable-gpu", "--hide-scrollbars"],
        )
        context = browser.new_context(device_scale_factor=1)

        def handle_route(route):
            url = route.request.url
            if "cdn.tailwindcss.com" in url:
                route.fulfill(status=200, content_type="application/javascript", body=TAILWIND_JS)
            elif url.startswith("http://local.fonts/"):
                fname = urlparse(url).path.lstrip("/")
                data = FONT_BYTES.get(fname)
                if data:
                    route.fulfill(status=200, content_type="font/woff2", body=data)
                else:
                    route.abort()
            elif "fonts.googleapis.com" in url:
                route.fulfill(status=200, content_type="text/css", body=FONT_CSS)
            else:
                route.abort()

        context.route("**/*", handle_route)
        page = context.new_page()
        render_project(page, "prd1")
        render_project(page, "prd2")
        browser.close()

    print(f"Rendering complete in {time.time() - t0:.1f}s. Computing pixel diffs...", flush=True)

    manifest = json.loads((ROOT / "screen-alignment-manifest.json").read_text(encoding="utf-8"))
    diff_dir = ROOT / "diffs/prd1-vs-prd2"
    diff_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for pair in manifest["exactMatched"]:
        p1 = pair["prd1"]
        p2 = pair["prd2"]
        safe_key = re.sub(r"[^A-Za-z0-9._-]", "_", f"{pair['matchKey']}__{p1['id']}")
        diff_png = diff_dir / f"{safe_key}-diff.png"
        px = compute_pixel_diff(
            ROOT / "renders/prd1" / f"{p1['id']}.png",
            ROOT / "renders/prd2" / f"{p2['id']}.png",
            diff_png,
        )
        d1 = json.loads((ROOT / "dom/prd1" / f"{p1['id']}.json").read_text(encoding="utf-8"))
        d2 = json.loads((ROOT / "dom/prd2" / f"{p2['id']}.json").read_text(encoding="utf-8"))

        # Compare visible text & banned terms
        t1_lines = [x.strip() for x in d1["visibleText"].splitlines() if x.strip()]
        t2_lines = [x.strip() for x in d2["visibleText"].splitlines() if x.strip()]
        set1, set2 = set(t1_lines), set(t2_lines)
        added_lines = [x for x in t2_lines if x not in set1][:20]
        removed_lines = [x for x in t1_lines if x not in set2][:20]

        banned1 = [term for term in BANNED_TERMS if term in d1["visibleText"]]
        banned2 = [term for term in BANNED_TERMS if term in d2["visibleText"]]

        results.append({
            "matchKey": pair["matchKey"],
            "prd1Id": p1["id"],
            "prd2Id": p2["id"],
            "prd1Title": p1["title"],
            "prd2Title": p2["title"],
            "sameTitle": pair["sameTitle"],
            "diffPng": f"diffs/prd1-vs-prd2/{safe_key}-diff.png",
            "pixel": px,
            "domDiff": {
                "overflow1": d1["viewport"]["scrollH"] > d1["viewport"]["vh"],
                "overflow2": d2["viewport"]["scrollH"] > d2["viewport"]["vh"],
                "scrollH1": d1["viewport"]["scrollH"],
                "scrollH2": d2["viewport"]["scrollH"],
                "activeHighlights1": len(d1["sidebar"]["activeHighlights"]),
                "activeHighlights2": len(d2["sidebar"]["activeHighlights"]),
                "leftBorderBars1": d1["sidebar"]["leftBorderBars"],
                "leftBorderBars2": d2["sidebar"]["leftBorderBars"],
                "workflowRedDot1": d1["sidebar"]["workflowHasRedDot"],
                "workflowRedDot2": d2["sidebar"]["workflowHasRedDot"],
                "account1": d1["sidebar"]["accountEntry"],
                "account2": d2["sidebar"]["accountEntry"],
                "zone0_1": d1["zone0"]["present"],
                "zone0_2": d2["zone0"]["present"],
                "wrappedBtns1": d1["buttons"]["wrappedButtons"],
                "wrappedBtns2": d2["buttons"]["wrappedButtons"],
                "flatBtns1": d1["buttons"]["flattenedButtons"],
                "flatBtns2": d2["buttons"]["flattenedButtons"],
                "switches1": d1["switches"],
                "switches2": d2["switches"],
                "drawer1": d1["drawerInfo"],
                "drawer2": d2["drawerInfo"],
                "redlines1": d1["redlines"],
                "redlines2": d2["redlines"],
                "banned1": banned1,
                "banned2": banned2,
                "addedTextLines": added_lines,
                "removedTextLines": removed_lines,
            },
        })

    # Also inspect unmatched screens for DOM & banned terms
    unmatched_audit = {"onlyInPrd1": [], "onlyInPrd2": []}
    for bucket, proj in [("onlyInPrd1", "prd1"), ("onlyInPrd2", "prd2")]:
        for item in manifest[bucket]:
            d = json.loads((ROOT / "dom" / proj / f"{item['id']}.json").read_text(encoding="utf-8"))
            unmatched_audit[bucket].append({
                "code": item["code"],
                "id": item["id"],
                "title": item["title"],
                "viewport": item["viewport"],
                "scrollH": d["viewport"]["scrollH"],
                "overflow": d["viewport"]["scrollH"] > d["viewport"]["vh"],
                "account": d["sidebar"]["accountEntry"],
                "zone0": d["zone0"]["present"],
                "wrappedBtns": d["buttons"]["wrappedButtons"],
                "flatBtns": d["buttons"]["flattenedButtons"],
                "redlines": d["redlines"],
                "banned": [t for t in BANNED_TERMS if t in d["visibleText"]],
            })

    out = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "totalPairs": len(results),
        "identicalPixelsCount": sum(1 for r in results if r["pixel"]["diffPixels"] == 0 and not r["pixel"]["sizeMismatch"]),
        "sizeMismatchCount": sum(1 for r in results if r["pixel"]["sizeMismatch"]),
        "maxDiffPct": max((r["pixel"]["diffPercentage"] for r in results), default=0),
        "meanDiffPct": round(sum(r["pixel"]["diffPercentage"] for r in results) / len(results), 3) if results else 0,
        "pairs": sorted(results, key=lambda x: x["pixel"]["diffPercentage"], reverse=True),
        "unmatchedAudit": unmatched_audit,
    }
    (ROOT / "prd1-vs-prd2-diff.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {len(results)} pairs compared, identical={out['identicalPixelsCount']}, meanDiff={out['meanDiffPct']}%, maxDiff={out['maxDiffPct']}%", flush=True)


if __name__ == "__main__":
    main()
