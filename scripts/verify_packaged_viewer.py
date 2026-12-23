import pathlib
from playwright.sync_api import sync_playwright

CHROME_BIN = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
VIEWER = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff/desktop-package/Sage-PRD-Code-Audit-20261223/visual-diff-viewer.html')

errs, page_errs = [], []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME_BIN, headless=True, args=['--disable-gpu', '--no-sandbox'])
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errs.append(str(e)))
    page.goto(f'file://{VIEWER}', wait_until='load')
    page.wait_for_timeout(300)
    st = page.evaluate("""() => ({
      records: DATA.records.length,
      imgs: Array.from(document.querySelectorAll('#detailPane img')).map(i => ({src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0}))
    })""")
    browser.close()

print('Packaged viewer records:', st['records'])
print('Packaged viewer imgs:', st['imgs'])
assert not errs and not page_errs, f"Errors: {errs} / {page_errs}"
assert all(x['ok'] for x in st['imgs']), f"Broken img: {st['imgs']}"
print("PACKAGED VIEWER 100% VERIFIED")
