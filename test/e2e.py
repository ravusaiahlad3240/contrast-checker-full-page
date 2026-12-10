"""End-to-end test: loads the extension in Chrome, scans a test page, and checks the popup.

Run from the repository root:  python3 test/e2e.py
"""
import os, shutil, subprocess, tempfile, time, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.dirname(HERE)                       # the extension folder (contains manifest.json)
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
results = []


def check(name, ok, detail=''):
    results.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + name, detail)


def start_servers():
    # Two local servers: the test page on 8000 and a cross-origin iframe on 8001.
    procs = [subprocess.Popen(['python3', '-m', 'http.server', port, '--bind', '127.0.0.1'],
                              cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
             for port in ('8000', '8001')]
    time.sleep(1.5)
    return procs


def main():
    servers = start_servers()
    profile = tempfile.mkdtemp(prefix='cc-profile-')
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                profile, executable_path=CHROME, headless=True, accept_downloads=True,
                viewport={'width': 1000, 'height': 700},
                args=['--no-sandbox', f'--disable-extensions-except={EXT}', f'--load-extension={EXT}'])
            worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event('serviceworker')
            ext_id = worker.url.split('/')[2]

            page = ctx.new_page()
            page.goto('http://127.0.0.1:8000/index.html')
            page.wait_for_load_state('load')
            page.wait_for_timeout(800)
            check('no boxes before the popup is opened', page.evaluate("!document.getElementById('cc-boxes')"))

            pop = ctx.new_page()
            pop.goto(f'chrome-extension://{ext_id}/popup.html')
            pop.wait_for_timeout(800)
            check('results hidden when the popup opens', pop.is_hidden('#summary'))
            check('no boxes after the popup opens', page.evaluate("!document.getElementById('cc-boxes')"))
            check('live re-check off by default', not pop.is_checked('#live'))
            check('deep scan on by default', pop.is_checked('#deep'))

            # The popup scans the active tab, so make the test page active first.
            cdp = ctx.new_cdp_session(page)
            activate = lambda: cdp.send('Target.activateTarget',
                                        {'targetId': cdp.send('Target.getTargetInfo')['targetInfo']['targetId']})
            activate()
            pop.evaluate("document.getElementById('scan').click()")
            pop.wait_for_selector('#summary:not([hidden])', timeout=120000)
            pop.wait_for_timeout(1500)

            total, npass, nfail = (int(pop.inner_text(i)) for i in ('#nTotal', '#nPass', '#nFail'))
            check('total checked is above zero', total > 0, str(total))
            check('failing text is found', nfail >= 4, str(nfail))
            fails = pop.evaluate("[...document.querySelectorAll('#list li .sample')].map(e => e.textContent)")
            check('planted failures are listed',
                  any('Visible low contrast' in f for f in fails) and any('Deep main low contrast' in f for f in fails))
            check('results list has no scroll area',
                  pop.evaluate("getComputedStyle(document.getElementById('list')).overflowY") == 'visible')
            check('red boxes are drawn on the page',
                  page.evaluate("document.querySelectorAll('#cc-boxes > div').length") > 0)

            page.evaluate('window.scrollTo(0, 900)')
            page.wait_for_timeout(400)
            check('boxes stay on their text after scrolling', page.evaluate(
                "[...document.querySelectorAll('#cc-boxes > div')].filter(d => !d.textContent).length > 0"))
            page.evaluate('window.scrollTo(0, 0)')

            activate()
            pop.evaluate("document.getElementById('filter').value = 'pass';"
                         "document.getElementById('filter').dispatchEvent(new Event('change'))")
            pop.wait_for_timeout(300)
            passes = pop.evaluate("[...document.querySelectorAll('#list li .badge')].map(e => e.textContent)")
            check('Pass filter shows only passing rows', len(passes) > 0 and all('pass' in b for b in passes))
            pop.evaluate("document.getElementById('filter').value = 'fail';"
                         "document.getElementById('filter').dispatchEvent(new Event('change'))")
            pop.evaluate("const f = document.getElementById('find'); f.value = 'Visible';"
                         "f.dispatchEvent(new Event('input'))")
            pop.wait_for_timeout(300)
            found = pop.evaluate("[...document.querySelectorAll('#list li .sample')].map(e => e.textContent)")
            check('search narrows the results', len(found) == 1 and 'Visible' in found[0], str(found))
            pop.evaluate("const f = document.getElementById('find'); f.value = '';"
                         "f.dispatchEvent(new Event('input'))")

            activate()
            pop.evaluate("document.getElementById('explainSel').value = 'h1';"
                         "document.getElementById('explain').click()")
            pop.wait_for_timeout(1500)
            out = pop.evaluate("document.getElementById('explainOut').hidden ? '' : document.getElementById('explainOut').textContent")
            check('explain tool answers a selector', 'No element matches' in out, out[:60])

            activate()
            with pop.expect_download(timeout=60000) as dl:
                pop.evaluate("document.getElementById('xlsx').click()")
            download = dl.value
            saved = os.path.join(tempfile.mkdtemp(), download.suggested_filename)
            download.save_as(saved)
            is_xlsx = zipfile.is_zipfile(saved) and os.path.getsize(saved) > 1000
            check('Excel report downloads as a spreadsheet', is_xlsx, download.suggested_filename)
            ctx.close()
    finally:
        for s in servers:
            s.terminate()
        shutil.rmtree(profile, ignore_errors=True)
    print(f'\n{sum(results)}/{len(results)} checks passed')
    raise SystemExit(0 if all(results) else 1)


if __name__ == '__main__':
    main()
