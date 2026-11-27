from playwright.sync_api import sync_playwright, expect

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium')
    for mode in ('web', 'mobile'):
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto('http://127.0.0.1:8000/')
        page.locator('[data-act="project:n"]:visible').first.click()
        page.locator(f'[data-format="{mode}"]:visible').first.click()
        for item_id in ('apt', 'house', 'pent', 'loft', 'villa', 'sky'):
            page.evaluate("id => {s().selected=id;s().photo=0;go('detail')}", item_id)
            assert page.locator('.gallery button').count() == 4
            for index in range(4):
                page.locator(f'[data-act="photo:{index}"]').click()
                photo = page.locator('.detailphoto')
                photo.scroll_into_view_if_needed()
                page.wait_for_function("() => document.querySelector('.detailphoto').naturalWidth > 0")
                if index:
                    assert item_id in photo.get_attribute('src')
            page.locator('.detailphoto').click()
            expect(page.locator('dialog')).to_be_visible()
            page.keyboard.press('ArrowRight')
            expect(page.locator('.lightbox-count')).to_have_text('1 / 4')
            page.keyboard.press('Escape')
            expect(page.locator('dialog')).to_have_count(0)
            page.evaluate("go('plan')")
            plan = page.locator('.detailphoto.plan')
            plan.scroll_into_view_if_needed()
            assert f'{item_id}-plan.svg' in plan.get_attribute('src')
            page.wait_for_function("() => document.querySelector('.detailphoto.plan').naturalWidth > 0")
        page.evaluate("s().selected='villa';go('mortgage')")
        assert page.locator('#mortPrice').input_value() == '89500000'
        page.locator('#mortRate').fill('0')
        assert 'NaN' not in page.locator('#mortresult').inner_text()
        page.evaluate("s().selected='apt';go('mortgage')")
        assert page.locator('#mortPrice').input_value() == '38500000'
        assert not errors, errors
        print(f'PASS {mode}: 6 галерей, планировки, увеличение и ипотека')
        page.close()
    browser.close()
