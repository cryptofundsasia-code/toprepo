"""Run with Playwright Chromium after data.js is generated."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (1350, 375, 320):
        page = browser.new_page(viewport=dict(width=width, height=900))
        page.set_default_timeout(5000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.route('https://**/*', lambda route: route.abort())
        page.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        assert page.evaluate('document.documentElement.scrollWidth') <= width
        assert page.locator('article').count() == 25
        page.click('#more')
        assert page.locator('article').count() == 50
        for category in ["Map","GIS","GeoAI","Spatial Data","Remote sensing","EarthAI","Digital Twin","SLAM","Drone","Robots"]:
            button = page.locator('#cats button').filter(has_text=category)
            expected = page.evaluate('cat => TOPREPO.rows.filter(r => r.cats.includes(cat)).length', category)
            assert button.get_attribute('data-count') == str(expected)
            button.click()
            assert page.locator('article').count() == min(expected,25)
            if expected:
                assert category in page.locator('article').first.locator('.tag').all_text_contents()
        page.locator('#cats button', has_text='Video').click()
        page.locator('article').first.wait_for()
        page.select_option('#lang', label=page.locator('.lang').first.inner_text().strip())
        name = page.locator('.bookmark').first.get_attribute('data-name')
        location = page.evaluate('name => TOPREPO.rows.find(r=>r.name===name).country', name)
        page.select_option('#country', label=location)
        page.fill('#query', name)
        page.locator('.bookmark').first.click()
        page.click('#saved')
        assert page.locator('article').count() == 1
        page.locator('.bookmark').click()
        assert page.locator('article').count() == 0
        page.click('#all')
        page.click('#reset')
        page.select_option('#period','7')
        assert page.locator('article').count() == 25
        assert not errors, errors
        page.close()
    browser.close()
