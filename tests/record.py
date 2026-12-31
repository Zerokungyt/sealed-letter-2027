"""Record live desktop and touch rehearsals using Chrome's own frame timestamps.

Install tests/requirements.txt plus imageio-ffmpeg. Start the Vite dev server.
No production clock override, playback seeking or animation speed changes.
"""
from base64 import b64decode
from bisect import bisect_right
from pathlib import Path
import os
import subprocess
import time

from imageio_ffmpeg import get_ffmpeg_exe
from playwright.sync_api import sync_playwright, expect

OUT = Path('.qa/letter')
OUT.mkdir(parents=True, exist_ok=True)


def encode(frames, stop, name):
    # Chrome skips unchanged frames. Hold each until its successor arrives.
    frames.sort(key=lambda pair: pair[0])
    stamps = [t for t,_ in frames]
    rate = 60
    duration = stop-stamps[0]
    assert 4 < duration < 25, duration
    path = OUT / f'{name}.mp4'
    command = [get_ffmpeg_exe(), '-loglevel', 'error', '-y', '-f', 'mjpeg',
               '-framerate', str(rate), '-i', 'pipe:0', '-an', '-c:v', 'libx264',
               '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p',
               '-movflags', '+faststart', str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for k in range(round(duration*rate)):
            i = bisect_right(stamps, stamps[0]+k/rate)-1
            process.stdin.write(frames[i][1])
        process.stdin.close()
        assert process.wait() == 0
    print(name, 'frames captured', len(frames), 'seconds', round(duration,2), 'bytes', path.stat().st_size, flush=True)


def record(browser, phone, before):
    name = ('phone' if phone else 'desktop') + ('-before-midnight' if before else '-after-midnight')
    width,height = (390,844) if phone else (1280,800)
    page = browser.new_page(viewport=dict(width=width,height=height), has_touch=phone,
                            is_mobile=phone, device_scale_factor=2 if phone else 1)
    seconds = 22 if before else -10
    page.goto(f'http://127.0.0.1:5173/?qa-seconds={seconds}',wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    page.evaluate("document.querySelector('#seal img').decode()")
    session = page.context.new_cdp_session(page)
    frames = []

    def receive(frame):
        frames.append((frame['metadata']['timestamp'], b64decode(frame['data'])))
        session.send('Page.screencastFrameAck', {'sessionId':frame['sessionId']})

    session.on('Page.screencastFrame',receive)
    session.send('Page.startScreencast',{'format':'jpeg','quality':96,'everyNthFrame':1})
    page.wait_for_timeout(850)

    def press(selector):
        control = page.locator(selector)
        control.tap() if phone else control.click()

    press('#seal')
    if before:
        expect(page.locator('#return')).to_be_focused()
        page.wait_for_timeout(1900)
        press('#return')
        expect(page.locator('#seal')).to_be_focused()
        page.mouse.move(3,3)
        page.wait_for_timeout(900)
        assert not page.locator('.letter').count()
    else:
        expect(page.locator('main')).to_have_attribute('data-state','open',timeout=8000)
        expect(page.locator('.cats')).to_be_visible()
        expect(page.locator('.signature')).to_have_text('by Lukinn')
        expect(page.locator('#fireworks')).to_be_hidden(timeout=8500)
        page.wait_for_timeout(950)
    stop = time.time()
    session.send('Page.stopScreencast')
    assert page.evaluate('scrollY === 0')
    page.close()
    encode(frames, stop, name)


with sync_playwright() as driver:
    browser = driver.chromium.launch(channel=os.getenv('CHROME_CHANNEL','chrome') or None)
    for mobile in [False,True]:
        for early in [True,False]:
            record(browser,mobile,early)
    browser.close()
