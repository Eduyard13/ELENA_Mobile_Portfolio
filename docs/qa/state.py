from playwright.sync_api import sync_playwright, expect

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium')
    for project, item in [('v', 'salad'), ('n', 'villa'), ('w', 'aligner')]:
        for mode in ('web', 'mobile'):
            page = browser.new_page(viewport={'width': 1440, 'height': 900})
            errors, external = [], []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('request', lambda request: external.append(request.url) if not request.url.startswith(('http://127.0.0.1:8000/', 'data:')) else None)
            page.goto('http://127.0.0.1:8000/')
            page.locator(f'[data-act="project:{project}"]:visible').first.click()
            page.locator(f'[data-format="{mode}"]:visible').first.click()
            page.evaluate("id => {s().selected=id;go('detail')}", item)
            page.locator(f'#screen [data-act="fav:{item}"]').click()
            assert page.evaluate('id => s().fav.includes(id)', item)
            page.reload()
            assert page.evaluate('id => s().fav.includes(id)', item)
            assert page.evaluate('[key,format,view]') == [project, mode, 'detail']
            page.locator(f'#screen [data-act="fav:{item}"]').click()
            assert not page.evaluate('id => s().fav.includes(id)', item)
            page.evaluate("go('catalog')")
            page.locator('#search').fill('не найдено')
            expect(page.locator('.catalogcount')).to_have_text('Найдено: 0')
            page.locator('[data-act=clearfilters]').click()
            assert page.locator('#search').input_value() == ''
            assert page.locator('#results .item').count() == page.evaluate('items().length')
            page.evaluate("all.v.name='Тест V';all.n.name='Тест N';all.w.name='Тест W';save();go('settings')")
            page.locator('#screen [data-act=reset]').click()
            page.keyboard.press('Escape')
            assert page.evaluate('s().name') == f'Тест {project.upper()}'
            page.locator('#screen [data-act=reset]').click()
            page.locator('#modal [data-act=confirmreset]').click()
            assert page.evaluate('s().name') == 'Александр'
            for other in {'v', 'n', 'w'} - {project}:
                assert page.evaluate('project => all[project].name', other) == f'Тест {other.upper()}'
            assert not errors, errors
            assert not external, external
            print(f'PASS {project} {mode}: избранное, фильтры, сброс проекта, локальная работа')
            page.close()
    browser.close()
