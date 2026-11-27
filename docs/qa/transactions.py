from playwright.sync_api import sync_playwright, expect

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium')
    for project in ('v', 'n', 'w'):
        for mode in ('mobile', 'web'):
            page = browser.new_page(viewport={'width': 1440, 'height': 900})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto('http://127.0.0.1:8000/')
            page.locator(f'[data-act="project:{project}"]:visible').first.click()
            page.locator(f'[data-format="{mode}"]:visible').first.click()
            if project == 'v':
                page.evaluate("s().selected='scallop';go('detail')")
                page.locator('#screen [data-act="add:scallop"]').click()
                page.evaluate("s().selected='tartar';go('detail')")
                page.locator('#screen [data-act="add:tartar"]').click()
                page.locator('#screen [data-act="go:cart"]').click()
                assert page.evaluate('cartTotal()') == 2480
                page.locator('#screen [data-act="go:checkout"]').click()
                page.locator('#screen [data-act="submitorder"]').click()
                expect(page.get_by_text('Заказ оформлен', exact=True)).to_be_visible()
                assert page.evaluate('s().orders.length') == 1
            else:
                item = 'villa' if project == 'n' else 'implant'
                page.evaluate("id => {s().selected=id;go('detail')}", item)
            page.locator('[data-act="startbook"]:visible').first.click()
            if project == 'w':
                page.locator('#screen [data-act="doctor:d3"]').click()
                page.locator('#screen [data-act="go:date"]').click()
            page.locator('#screen .day.avail').first.click()
            page.locator('#screen [data-act="go:time"]').click()
            page.locator('#screen [data-act^="time:"]').first.click()
            page.locator('#screen [data-act="go:review"]').click()
            page.locator('#screen [data-act="submitbook"]').click()
            assert page.evaluate('s().bookings.length') == 1
            if project == 'n':
                assert page.evaluate('s().bookings[0].subject') == 'Семейная вилла'
            if project == 'w':
                assert page.evaluate('s().bookings[0].subject') == 'Имплантация'
                assert page.evaluate('s().bookings[0].doctor') == 'Михаил Соколов'
            page.locator('#screen [data-act="history:bookings"]').click()
            page.locator('#screen [data-act^="cancel:"]').first.click()
            page.locator('#modal [data-act^="confirmcancel:"]').click()
            assert page.evaluate('s().bookings[0].cancelled')
            page.reload()
            assert page.evaluate('project => all[project].bookings[0].cancelled', project)
            assert not errors, errors
            print(f'PASS {project} {mode}: запись, история, отмена, сохранение')
            page.close()
    browser.close()
