"""End-to-end checks against the local Vite servers. Only browser time is simulated."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
import sys

from PIL import Image
from playwright.sync_api import expect, sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
DEV = 'http://127.0.0.1:5173/'
PROD = 'http://127.0.0.1:4173/'
TARGET = datetime(2026, 12, 31, 17, tzinfo=timezone.utc)
OUT = Path('.qa/letter')
OUT.mkdir(parents=True, exist_ok=True)
ERRORS = []
PASSED = []
SIZES = [(320,568),(360,640),(375,667),(390,844),(430,932),(768,1024),
         (568,320),(844,390),(930,520),(1024,768),(1280,640),(1366,768),(1440,900),(1920,1080)]
WISHES = [
    'ขอให้ปี 2027 เป็นปีที่ใจดีกับเธอ', 'มีเรื่องราวดี ๆ ให้ได้จดจำ', 'มีรอยยิ้มมากกว่าน้ำตา',
    'ขอให้ทุกความตั้งใจค่อย ๆ ผลิบาน', 'และทุกความฝันเข้าใกล้ความจริงขึ้นอีกนิด',
    'แม้บางวันจะเหนื่อยล้า', 'ก็ขอให้เธอมีพื้นที่ให้พักใจ', 'และมีความสุขกับสิ่งเล็ก ๆ รอบตัวเสมอ',
    'สุขสันต์วันปีใหม่นะ ♡',
]


def passed(label):
    PASSED.append(label)
    print('PASS', label, flush=True)


def new(browser, w=1280, h=800, reduced=False, phone=False, zone='America/Los_Angeles'):
    page = browser.new_page(viewport={'width':w, 'height':h}, timezone_id=zone,
        device_scale_factor=2 if phone else 1, has_touch=phone, is_mobile=phone,
        reduced_motion='reduce' if reduced else 'no-preference')
    page.set_default_timeout(9000)
    page.on('pageerror', lambda e: ERRORS.append(str(e)))
    page.on('console', lambda m: ERRORS.append(m.text) if m.type == 'error' else None)
    page.on('response', lambda res: ERRORS.append(f'{res.url}: {res.status}') if res.status >= 400 else None)
    page.on('request', lambda req: ERRORS.append(req.url) if not req.url.startswith((DEV,PROD,'data:')) else None)
    return page


def visit(page, url):
    page.goto(url, wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    expect(page.locator('#year svg')).to_have_count(4)
    expect(page.locator('#seal')).to_have_accessible_name('แตะตราครั่งเพื่อเปิดจดหมาย')
    assert page.evaluate("getComputedStyle(document.documentElement).backgroundColor") == 'rgb(32, 32, 31)'


def snap(page, name, full=False):
    page.screenshot(path=OUT / f'{name}.png', full_page=full)


def sealed(page, waiting=False):
    assert not page.locator('.letter,.cats,.bouquet,.signature,audio,video').count()
    assert 'Happy New Year' not in page.locator('body').text_content()
    expect(page.locator('#fireworks')).to_be_hidden()
    expect(page.locator('#seal')).to_be_enabled()
    expect(page.locator('main')).to_have_attribute('data-state', 'waiting' if waiting else 'sealed')
    assert page.evaluate("""waiting => {
        const layer = document.querySelector('#waiting')
        return layer.inert !== waiting && document.querySelector('.envelope').inert === waiting
          && scrollY === 0 && document.documentElement.scrollHeight === innerHeight
          && (getComputedStyle(document.querySelector('.until p')).visibility === 'hidden' || waiting)
    }""", waiting)
    assert page.locator('.hinge').evaluate("el => getComputedStyle(el).transform") == 'none'


def timer(page):
    return page.locator('#countdown strong').all_text_contents()


def jump(page, dt):
    page.clock.set_fixed_time(dt)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def letter(page):
    expect(page.locator('main')).to_have_attribute('data-state', 'open', timeout=8000)
    expect(page.locator('#title')).to_be_focused()
    expect(page.locator('#title')).to_have_text('Happy New Year 2027')
    expect(page.locator('.signature')).to_have_text('by Lukinn')
    expect(page.locator('#waiting')).to_be_hidden()
    assert page.locator('.letter').count() == 1
    lines = [s.strip() for p in page.locator('.letter p').all_inner_texts() for s in p.splitlines()]
    assert lines == WISHES, lines
    page.evaluate('document.fonts.ready')
    assert page.evaluate("""() => {
        const loaded = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family)
        return ['Charm','Pinyon Script','Mrs Saint Delafield'].every(font => loaded.includes(font))
    }""")
    expect(page.locator('.cats')).to_be_visible()
    page.locator('.cats').evaluate('img => img.decode()')
    bouquets = page.locator('.bouquet')
    expect(bouquets).to_have_count(2)
    bouquets.evaluate_all('images => Promise.all(images.map(img => img.decode()))')
    assert page.evaluate("""() => {
        const css = s => getComputedStyle(document.querySelector(s))
        return css('.front').filter.includes('blur(10px)') && css('.letter').filter === 'none'
            && css('.middle').filter === 'none' && css('.letter').opacity === '1'
            && !document.querySelector('.letter').inert
    }""")


def timing(browser):
    js = ''.join(path.read_text(encoding='utf8') for path in Path('dist/assets').glob('*.js'))
    assert js and not any(s in js for s in ['qa-seconds', 'qa-motion', 'qa-clock', 'localClock', 'localhost', '127.0.0.1'])
    page = new(browser, reduced=True)
    requests = []
    page.on('request', lambda req: requests.append(req.url))
    page.clock.set_fixed_time(TARGET-timedelta(days=2,hours=1,minutes=10,seconds=3))
    visit(page, PROD+'?qa-seconds=0&qa-motion=full')
    sealed(page)
    assert timer(page) == ['49','10','03']
    page.keyboard.press('Tab')
    expect(page.locator('#seal')).to_be_focused()
    page.keyboard.press('Tab')
    expect(page.locator('#motion-option')).to_be_focused()
    page.keyboard.press('Enter')
    expect(page.locator('#motion-option')).to_have_text('เปิดภาพเคลื่อนไหว')
    page.keyboard.press('Shift+Tab')
    expect(page.locator('#seal')).to_be_focused()
    page.keyboard.press('Enter')
    expect(page.locator('#return')).to_be_focused()
    assert abs(page.locator('#waiting').bounding_box()['y']) < 1
    expect(page.locator('.until p')).to_have_text('อีกนิดเดียว แล้วค่อยเปิดจดหมายด้วยกันนะ')
    sealed(page, waiting=True)
    assert page.evaluate('document.getAnimations().length') == 0
    passed('Production excludes the QA clock, ignores the query and shows total hours in Los Angeles')
    page.keyboard.press('Space')
    expect(page.locator('#seal')).to_be_focused()
    assert page.evaluate('scrollY') == 0
    jump(page, TARGET-timedelta(milliseconds=1))
    assert timer(page) == ['00','00','01']
    page.locator('#seal').click()
    sealed(page, waiting=True)
    page.reload(wait_until='networkidle')
    sealed(page)
    assert timer(page) == ['00','00','01'] and page.evaluate('scrollY') == 0
    assert not any('cats-' in url or 'roses-' in url or '/letter-' in url for url in requests)
    page.locator('#motion-option').click()
    passed('Keyboard return, visibility catch-up, final millisecond locked and pre-midnight refresh')
    page.locator('#seal').click()
    sealed(page, waiting=True)
    jump(page, TARGET)
    assert timer(page) == ['00']*3
    expect(page.locator('#countdown')).to_be_hidden()
    expect(page.locator('#invitation')).to_be_visible()
    sealed(page, waiting=True)
    # A stale invitation must still check absolute time on activation.
    page.clock.set_fixed_time(TARGET-timedelta(seconds=1))
    page.locator('#invitation').dispatch_event('click')
    sealed(page, waiting=True)
    jump(page, TARGET)
    page.locator('#invitation').focus()
    page.keyboard.press('Enter')
    letter(page)
    expect(page.locator('#fireworks')).to_be_hidden()
    assert page.evaluate('document.getAnimations().length') == 0
    snap(page, 'reduced')
    passed('Exact midnight, stale action recheck, keyboard opening, instant reduced motion and no fireworks')
    jump(page, TARGET-timedelta(minutes=1))
    page.reload(wait_until='networkidle')
    sealed(page)
    assert timer(page) == ['00','01','00']
    jump(page, TARGET+timedelta(days=140))
    page.reload(wait_until='networkidle')
    sealed(page)
    assert timer(page) == ['00']*3
    page.locator('#seal').click()
    letter(page)
    passed('No persisted unlock before midnight, fresh sealed visit 140 days later, direct seal opening')
    page.close()


def bounds(page, selectors):
    bad = page.evaluate("""selectors => {
        const w = document.documentElement.clientWidth
        return selectors.filter(s => {
            const b = document.querySelector(s).getBoundingClientRect()
            return b.left < -1 || b.right > w+1 || b.width <= 0 || document.body.scrollWidth > w
        })
    }""", selectors)
    assert not bad, (page.viewport_size, bad)


def sizes(browser):
    page = new(browser, reduced=True, zone='Asia/Tokyo')
    page.clock.set_fixed_time(TARGET-timedelta(hours=4000))
    visit(page, PROD)
    page.locator('#motion-option').click()
    for w,h in SIZES:
        page.set_viewport_size(dict(width=w, height=h))
        bounds(page, ['.envelope','#seal','#prompt','#year','#countdown','.until p','#return'])
        box = page.locator('#prompt').bounding_box()
        assert box['y']+box['height'] <= h
        option = page.locator('#motion-option').bounding_box()
        assert option['y']+option['height'] <= h, (w,h,option)
        assert page.locator('#seal').bounding_box()['width'] >= 44
        assert page.locator('#waiting').bounding_box()['height'] <= h+1
        assert timer(page) == ['4000','00','00']
        if w in [320,768,844]:
            snap(page, f'{w}-sealed')
        page.locator('#seal').click()
        sealed(page, waiting=True)
        edge = page.locator('.envelope').bounding_box()['y']
        words = page.locator('.until p').bounding_box()
        assert words['y']+words['height'] < edge < h, (w,h,words,edge)
        if w in [320,768,844]:
            snap(page, f'{w}-timer')
        page.locator('#return').click()
        sealed(page)
    jump(page, TARGET)
    page.locator('#seal').click()
    letter(page)
    for w,h in SIZES:
        page.set_viewport_size(dict(width=w, height=h))
        bounds(page, ['.letter','#title','.cats','.signature'])
        assert page.evaluate("""() => {
            const rect = s => document.querySelector(s).getBoundingClientRect()
            const sheet = rect('.letter'), cats = rect('.cats'), sig = rect('.signature')
            const [left, right] = [...document.querySelectorAll('.bouquet')].map(img => img.getBoundingClientRect())
            return sheet.top >= 0 && sheet.bottom <= document.body.scrollHeight+1
               && left.left > sheet.left && left.right <= cats.left+1 && left.bottom < sheet.bottom
               && right.left > cats.right && right.right < sheet.right && right.bottom < sig.top
               && sig.bottom <= sheet.bottom && sig.right < sheet.right && cats.right < sig.left
               && [...document.querySelectorAll('.letter p')].every(p => {
                  const r = p.getBoundingClientRect(), face = p.parentElement.getBoundingClientRect()
                  return r.left >= sheet.left && r.right <= sheet.right && r.bottom <= face.bottom+1
               })
        }"""), (w,h)
        if w in [320,768,844]:
            snap(page, f'{w}-letter', True)
    passed(f'{len(SIZES)} layouts in Tokyo, four-digit hours, seal size, reading bounds and signature clearance')
    page.close()


def animated(browser, phone):
    label = 'phone' if phone else 'desktop'
    page = new(browser, 390 if phone else 1440, 844 if phone else 900, phone=phone, reduced=phone)
    def press(selector):
        control = page.locator(selector)
        control.tap() if phone else control.click()
    page.clock.install(time=TARGET-timedelta(seconds=10))
    visit(page, PROD)
    sealed(page)
    assert 0 < int(timer(page)[2]) <= 10
    snap(page,label+'-sealed')
    # Sample actual layout and the compositor clock without pausing playback.
    page.evaluate("""() => {
        const envelope = document.querySelector('.envelope')
        const year = document.querySelector('#year')
        const opacity = s => +getComputedStyle(document.querySelector(s)).opacity
        const initial = envelope.getBoundingClientRect().top
        const url = location.href
        window.motionLog = []
        window.fixed = true
        function observe() {
            const state = document.querySelector('main').dataset.state
            if (state === 'opening') return
            fixed &&= !scrollY && innerHeight === document.documentElement.scrollHeight &&
                url === location.href && document.querySelector('.envelope') === envelope
            const track = envelope.getAnimations()[0]
            if (track) {
                const {duration, delay, direction} = track.effect.getTiming()
                const progress = track.effect.getComputedTiming().progress
                motionLog.push({state, duration, delay, direction, time: track.currentTime, progress,
                    y:envelope.getBoundingClientRect().top-initial, year:year.getBoundingClientRect().top,
                    details:opacity('#details'), arrow:opacity('#return')})
            }
            requestAnimationFrame(observe)
        }
        observe()
    }""")
    initial = page.locator('.envelope').bounding_box()
    press('#seal')
    expect(page.locator('#return')).to_be_focused()
    sealed(page, waiting=True)
    snap(page,label+'-timer')
    lowered = page.locator('.envelope').bounding_box()
    assert lowered['y'] > initial['y'] + initial['height'] and lowered['y'] < page.viewport_size['height']
    press('#return')
    expect(page.locator('#seal')).to_be_focused()
    sealed(page)
    assert page.locator('.envelope').bounding_box() == initial
    snap(page,label+'-returned')
    assert page.evaluate('fixed')
    samples = page.evaluate('motionLog')
    travel = lowered['y'] - initial['y']
    for state, delay, direction in [('lowering',0,'normal'), ('returning',400,'reverse')]:
        frames = [f for f in samples if f['state'] == state]
        assert all(f['duration']==900 and f['delay']==delay and f['direction']==direction for f in frames)
        moving = [f for f in frames if .01 < f['progress'] < .99]
        assert len(moving) >= 6
        assert all(f['details'] == f['arrow'] == 0 for f in moving)
        assert all(abs(f['progress']*travel-f['y']) < 2 for f in frames), frames
        assert any(0 < f['details'] < 1 and f['arrow']==0 for f in frames)
        assert any(0 < f['arrow'] < 1 for f in frames)
        path = [f['y'] for f in frames]
        assert path == sorted(path, reverse=state=='returning')
        assert (moving[-1]['year']-moving[0]['year'])*(-1 if delay==0 else 1) > 10
    passed(label+' original envelope slides 900 ms, year rises, staggered fades reverse, no scroll or navigation')
    press('#seal')
    expect(page.locator('#return')).to_be_focused()
    assert int(timer(page)[2]) < 9
    expect(page.locator('#invitation')).to_be_visible(timeout=10000)
    page.wait_for_timeout(500)
    sealed(page, waiting=True)
    assert timer(page) == ['00']*3
    snap(page,label+'-invitation')
    passed(label+' live countdown switches in place to midnight invitation')
    page.evaluate("""() => {
      window.samples = []
      function sample() {
        const state = document.querySelector('main').dataset.state
        const matrix = s => new DOMMatrix(getComputedStyle(document.querySelector(s)).transform)
        if (state === 'opening') {
          samples.push([matrix('.front').m42, matrix('#seal').m11, matrix('.hinge').m22,
            matrix('.letter').m42, matrix('.turn').m22, matrix('.upper').m22, matrix('.lower').m22])
        }
        if (state !== 'open') requestAnimationFrame(sample)
      }
      requestAnimationFrame(sample)
    }""")
    press('#invitation')
    page.evaluate("""() => {
        for (let i=0;i<15;i++) {
          document.querySelector('#invitation').dispatchEvent(new MouseEvent('click'))
          document.querySelector('#seal').dispatchEvent(new MouseEvent('click'))
        }
    }""")
    page.wait_for_function("document.querySelector('main').dataset.state === 'opening'")
    assert page.evaluate('scrollY') == 0
    letter(page)
    snap(page,label+'-letter')
    data = list(zip(*page.evaluate('samples')))
    assert min(data[0]) < -5 and max(data[1]) > 1.1 and min(data[3]) < -50
    for i in [2,4,5,6]:
        assert min(data[i]) < -.95 and max(data[i]) > .95 and any(abs(x)<.9 for x in data[i]), i
    passed(label+' rapid presses, seal release, hinged flap, spring, year turn and two rotating paper folds')
    expect(page.locator('#fireworks')).to_be_visible()
    assert page.evaluate("""() => {
        const c = document.querySelector('#fireworks')
        const pixels = c.getContext('2d').getImageData(0,0,c.width,c.height).data
        let visible = 0
        for (let i=3;i<pixels.length;i+=4) if (pixels[i]>12) visible++
        return visible > 100 && document.elementFromPoint(innerWidth/2,innerHeight/2).closest('.letter') !== null
    }""")
    if phone:
        page.keyboard.press('Escape')
    expect(page.locator('#fireworks')).to_be_hidden(timeout=8500)
    assert page.locator('#fireworks').evaluate('c=>c.width === 1 && c.height === 1')
    snap(page,label+'-still')
    passed(label+' Thai lines, loaded handwriting, signed cat print, sharp foreground and fireworks behind it with cleanup')

    # Separate playback for frame inspection. Avoid depending on screenshot duration
    # when capturing the edge of the digit or the angle of a moving fold.
    page.emulate_media(reduced_motion='no-preference')
    visit(page,PROD)
    press('#seal')
    page.wait_for_function("document.querySelector('main').dataset.state === 'opening'")
    page.evaluate("""() => {
        window.timeline = document.getAnimations()
        timeline.forEach(a => a.pause())
    }""")
    page.evaluate("document.fonts.ready")
    page.locator('.cats').evaluate('img => img.decode()')
    for t, frame in [(640,'release'), (1110,'flap'), (1720,'pocket'), (2300,'lift'),
                     (2660,'turn'), (3080,'2027'), (3990,'unfold')]:
        page.evaluate('t => timeline.forEach(a => a.currentTime = t)', t)
        snap(page, label+'-'+frame)
    page.close()


def recheck(browser):
    page = new(browser, zone='Asia/Bangkok')
    page.clock.set_fixed_time(TARGET-timedelta(seconds=2))
    visit(page, PROD)
    page.locator('#seal').click()
    page.wait_for_timeout(330)
    jump(page,TARGET)
    expect(page.locator('#return')).to_be_focused()
    sealed(page, waiting=True)
    page.locator('#invitation').click()
    page.wait_for_function("document.querySelector('main').dataset.state === 'returning'")
    jump(page,TARGET-timedelta(seconds=18))
    expect(page.locator('#seal')).to_be_enabled()
    sealed(page)
    assert timer(page) == ['00','00','18']
    jump(page,TARGET)
    page.locator('#seal').click()
    expect(page.locator('main')).to_have_attribute('data-state','opening')
    page.emulate_media(reduced_motion='reduce')
    letter(page)
    passed('Bangkok production visit, clock rollback during return and direct seal press at midnight')
    page.close()


def tap_clock(browser):
    page = new(browser, 319, 761, phone=True, reduced=True)
    visit(page, DEV+'?qa-seconds=10')
    page.wait_for_timeout(11000)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    sealed(page)
    assert timer(page) == ['00','00','10']
    page.evaluate("""document.querySelector('#seal').addEventListener('click', () => {
        window.firstTap = performance.now()
    }, {once:true})""")
    center = page.locator('.envelope').bounding_box()['y']
    page.locator('#seal').tap()
    page.wait_for_timeout(350)
    assert page.locator('main').get_attribute('data-state') == 'lowering'
    assert center < page.locator('.envelope').bounding_box()['y'] < 700
    expect(page.locator('#return')).to_be_focused()
    assert 0 < int(timer(page)[2]) < 10
    page.locator('#return').tap()
    expect(page.locator('#seal')).to_be_focused()
    page.locator('#seal').tap()
    expect(page.locator('#return')).to_be_focused()
    assert 0 < int(timer(page)[2]) <= 7
    page.wait_for_function("!document.querySelector('#invitation').inert")
    elapsed = page.evaluate('performance.now()-firstTap')
    assert 9990 <= elapsed < 10500, elapsed
    sealed(page, waiting=True)
    assert timer(page) == ['00']*3
    print('Invitation after first tap (ms)',round(elapsed),flush=True)
    page.locator('#invitation').tap()
    expect(page.locator('main')).to_have_attribute('data-state', 'returning')
    expect(page.locator('main')).to_have_attribute('data-state', 'opening')
    expect(page.locator('#fireworks')).to_be_visible()
    letter(page)
    passed('Full seal transitions run by default on a reduced-motion device with a separate motion control')
    page.reload(wait_until='networkidle')
    sealed(page)
    assert timer(page) == ['00','00','10']
    passed('Ten-second rehearsal waits for the first tap, continues on return, resets on reload')
    page.close()


def dev_modes(browser):
    page = new(browser)
    visit(page,DEV+'?qa-seconds=150')
    page.locator('#seal').click()
    page.wait_for_timeout(280)
    page.emulate_media(reduced_motion='reduce')
    expect(page.locator('#return')).to_be_focused(timeout=650)
    sealed(page, waiting=True)
    page.locator('#return').click()
    sealed(page)
    page.emulate_media(reduced_motion='no-preference')
    visit(page,DEV+'?qa-seconds=-10')
    sealed(page)
    page.locator('#seal').click()
    page.wait_for_timeout(460)
    page.emulate_media(reduced_motion='reduce')
    letter(page)
    expect(page.locator('#fireworks')).to_be_hidden()
    passed('After-midnight rehearsal and switching to reduced motion during lift')
    page.close()
    with Image.open('src/cats.webp') as cats:
        assert cats.mode == 'RGBA' and cats.getpixel((0,0))[3] == 0
        # Check the dark coat, cream chest and blue iris of the two-cat print.
        r,g,b,a = cats.getpixel((183,285))
        assert max(r,g,b) < 100 and a > 220
        r,g,b,a = cats.getpixel((540,252))
        assert min(r,g,b) > 130 and a > 220
        assert sum(b > r+35 and b > 100 for r,g,b,a in cats.crop((422,90,505,145)).get_flattened_data()) > 60
    passed('Illustration transparency, Persian coat, Siamese chest and blue eyes')


with sync_playwright() as driver:
    browser = driver.chromium.launch(channel=os.getenv('CHROME_CHANNEL','chrome') or None)
    print('Chrome',browser.version, flush=True)
    timing(browser)
    sizes(browser)
    recheck(browser)
    tap_clock(browser)
    dev_modes(browser)
    animated(browser,False)
    animated(browser,True)
    assert not ERRORS, ERRORS
    passed('No console, script or HTTP errors and no third-party requests')
    report = dict(chrome=browser.version, passed=PASSED, errors=ERRORS, sizes=SIZES)
    (OUT/'results.json').write_text(json.dumps(report, indent=2,ensure_ascii=False)+'\n', encoding='utf8')
    browser.close()
