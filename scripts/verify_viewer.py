import pathlib, json
from playwright.sync_api import sync_playwright

CHROME_BIN = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
VIEWER = pathlib.Path('/Users/ll/Documents/Sage/.audit/prd-code-diff/reports/visual-diff-viewer.html')

errs = []
page_errs = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME_BIN, headless=True, args=['--disable-gpu', '--no-sandbox'])
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errs.append(str(e)))
    page.goto(f'file://{VIEWER}', wait_until='load')
    page.wait_for_timeout(300)
    stats = page.evaluate("""() => ({
      recordsCount: DATA.records.length,
      electronCount: DATA.electron.length,
      renderedItems: document.querySelectorAll('#screenList .item').length,
      topStatsText: document.getElementById('topStats')?.innerText || '',
      firstDetailH: document.querySelector('.toolbar strong')?.innerText || '',
      imgsCount: document.querySelectorAll('#detailPane img').length,
      imgsLoaded: Array.from(document.querySelectorAll('#detailPane img')).filter(i => i.complete && i.naturalWidth > 0).length
    })""")
    page.click("button:has-text('叠影滑块')")
    page.wait_for_timeout(150)
    slider_ok = page.evaluate("() => document.getElementById('sbox') !== null")
    page.click("button:has-text('Electron 13')")
    page.wait_for_timeout(200)
    elec_imgs = page.evaluate("() => ({total: document.querySelectorAll('#detailPane img').length, loaded: Array.from(document.querySelectorAll('#detailPane img')).filter(i => i.complete && i.naturalWidth > 0).length})")
    browser.close()

print('Viewer stats:', stats)
print('Slider OK:', slider_ok)
print('Electron tab imgs:', elec_imgs)
print('Console errors:', errs)
print('Page errors:', page_errs)
assert not errs and not page_errs, f"Errors: {errs} / {page_errs}"
assert stats['recordsCount'] == 167, f"Expected 167, got {stats['recordsCount']}"
assert slider_ok, "Slider mode failed"
print("ALL CHECKS PASSED")
