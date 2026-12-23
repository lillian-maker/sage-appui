import json, pathlib
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse, urlencode
import mimetypes

ROOT = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
HARNESS_DIR = ROOT / 'sanbao-upstream/apps/sage-shell/dist/web-harness'
CHROME_BIN = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
MIME_EXTRA = {'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.woff2':'font/woff2','.png':'image/png','.svg':'image/svg+xml','.json':'application/json; charset=utf-8','.css':'text/css; charset=utf-8'}
STATIC_CACHE = {'/' + fp.relative_to(HARNESS_DIR).as_posix(): (MIME_EXTRA.get(fp.suffix.lower()) or mimetypes.guess_type(fp.name)[0] or 'application/octet-stream', fp.read_bytes()) for fp in HARNESS_DIR.rglob('*') if fp.is_file()}

# Check where m61-a04b sits vs other screens in phase3a-screen-mapping.json
mapping = json.loads((ROOT / 'phase3a-screen-mapping.json').read_text())['screens']
a04b_idx = next(i for i, s in enumerate(mapping) if s['code'] == 'A04b')
print(f"A04b index in mapping: {a04b_idx} / {len(mapping)}")
for s in mapping[a04b_idx:a04b_idx+15]:
    print(" ", s['code'], s['scenario'], s['appPage'])

# Render A08c, A08d, A08e, A08f in a FRESH browser context to check if slash menu still appears!
targets = [s for s in mapping if s['code'] in ('A08c', 'A08d', 'A08e', 'A08f')]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME_BIN, headless=True, args=['--disable-gpu', '--hide-scrollbars', '--no-sandbox'])
    for scr in targets:
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        ctx.route('**/*', lambda r: r.fulfill(status=200, content_type=STATIC_CACHE.get('/index.html' if (urlparse(r.request.url).path or '/') == '/' else urlparse(r.request.url).path)[0], body=STATIC_CACHE.get('/index.html' if (urlparse(r.request.url).path or '/') == '/' else urlparse(r.request.url).path)[1]) if urlparse(r.request.url).hostname == 'sage.harness.local' and ('/index.html' if (urlparse(r.request.url).path or '/') == '/' else urlparse(r.request.url).path) in STATIC_CACHE else r.abort())
        page = ctx.new_page()
        qs = urlencode({'embedded':'1','hud':'hidden','mode':'fixture','scenario':scr['scenario'],'page':scr['appPage'],'theme':scr['theme'],'colorMode':scr['colorMode'],'scale':scr['scale']})
        page.goto(f'http://sage.harness.local/?{qs}', wait_until='domcontentloaded')
        page.wait_for_timeout(500)
        has_slash = page.evaluate('() => document.querySelector(".composer-slash-menu") !== null')
        ta_val = page.evaluate('() => document.querySelector("textarea")?.value || ""')
        cards = page.evaluate('() => Array.from(document.querySelectorAll(".commerce-diagnostics-card, .market-insights-card, .content-review-card, .det-calc-card, .sentiment-workflow-card, .sentiment-gate-card")).map(e => e.className)')
        print(f"FRESH {scr['code']}: has_slash={has_slash}, ta_val={repr(ta_val)}, scrollH={page.evaluate('() => document.documentElement.scrollHeight')}, textLen={page.evaluate('() => document.body.innerText.length')}")
        out_png = ROOT / 'renders/code' / f"{scr['screenId']}.fresh_check.png"
        page.screenshot(path=str(out_png), animations='disabled')
        ctx.close()
    browser.close()
