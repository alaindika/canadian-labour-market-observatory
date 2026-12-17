"""Local browser verification, run where Playwright/Chromium are available."""
from pathlib import Path
import argparse,json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--browser',default=None);a=p.parse_args()
errors=[];blocked=[]
with sync_playwright() as p:
    kwargs={'headless':True,'args':['--no-sandbox']}
    if a.browser:kwargs['executable_path']=str(Path(a.browser).resolve())
    b=p.chromium.launch(**kwargs)
    page=b.new_page(viewport={'width':1440,'height':1100},device_scale_factor=1)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('https://**/*',lambda route:(blocked.append(route.request.url),route.abort()))
    page.goto((ROOT/'reports/Canadian_Labour_Market_Observatory.html').as_uri(),wait_until='load')
    page.wait_for_function("document.querySelector('#activity-map').data !== undefined")
    out=ROOT/'tmp/screens';out.mkdir(parents=True,exist_ok=True)
    page.screenshot(path=str(out/'dashboard-top.png'))
    before=page.locator('#activity-map').evaluate('(e)=>e.data[0].customdata.reduce((s,x)=>s+x[1],0)')
    page.locator('#month').select_option('2026-09');page.locator('#noc').select_option('21211')
    page.wait_for_function("document.querySelector('#activity-map').layout.title.text.includes('21211')")
    after=page.locator('#activity-map').evaluate('(e)=>e.data[0].customdata.reduce((s,x)=>s+x[1],0)')
    assert after<before
    page.get_by_role('button',name='Français',exact=True).click()
    assert page.locator('#fr-panel').is_visible() and not page.locator('#en-panel').is_visible()
    page.locator('#skills').scroll_into_view_if_needed();page.screenshot(path=str(out/'dashboard-skills.png'))
    page.set_viewport_size({'width':390,'height':844});page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(out/'dashboard-mobile.png'))
    assert not errors,errors
    assert not blocked,blocked
    result={'status':'PASS','javascript_errors':errors,'external_requests':blocked,'filter_counts_before':before,'filter_counts_after':after,
            'checks':['offline render','month/NOC filtering','French heatmap toggle','desktop/mobile screenshots captured']}
    (ROOT/'reports/browser_test.json').write_text(json.dumps(result,indent=2));print(result)
    b.close()
