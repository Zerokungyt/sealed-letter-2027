"""Optional offline export for the two procedural stationery assets."""
from base64 import b64decode
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as driver:
    browser = driver.chromium.launch(channel=os.getenv('CHROME_CHANNEL', 'chrome') or None)
    page = browser.new_page()
    page.add_script_tag(path='artwork/stock.js')
    assets = {
        'paper': page.evaluate('paper()'),
        'wax': page.evaluate('svg => wax(svg)', Path('artwork/sprig.svg').read_text(encoding='utf-8')),
    }
    for name, data in assets.items():
        Path(f'src/{name}.webp').write_bytes(b64decode(data.split(',')[1]))
    browser.close()
