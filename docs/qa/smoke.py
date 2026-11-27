from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8000/'

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium')
    for width, height in [(1440, 900), (390, 844), (320, 800)]:
        page = browser.new_page(viewport={'width': width, 'height': height})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(URL)
        for project in ('v', 'n', 'w'):
            page.locator(f'[data-act="project:{project}"]:visible').first.click()
            for mode in ('mobile', 'web'):
                page.locator(f'[data-format="{mode}"]:visible').first.click()
                page.evaluate("go('catalog')")
                ids = page.evaluate('items().map(item => item[0])')
                for item_id in ids:
                    page.evaluate("id => {s().selected=id; s().photo=0; go('detail')}", item_id)
                    photo = page.locator('#screen .detailphoto')
                    photo.scroll_into_view_if_needed()
                    page.wait_for_function(
                        """() => {const image = document.querySelector('#screen .detailphoto'); return image && image.complete && image.naturalWidth > 0}"""
                    )
                page.evaluate("go('catalog')")
                page.locator('#search').fill('несуществующий поисковый запрос')
                assert 'Ничего не найдено' in page.locator('#results').inner_text()
                page.locator('#search').fill('')
                page.evaluate("go('contact')")
                page.locator('textarea[name=message]').fill('Проверка формы')
                other_mode = 'web' if mode == 'mobile' else 'mobile'
                page.locator(f'[data-format="{other_mode}"]:visible').first.click()
                assert page.locator('textarea[name=message]').input_value() == 'Проверка формы'
                page.locator('#contactform button[type=submit]').click()
                assert 'Обращение сохранено' in page.locator('#screen').inner_text()
                assert page.evaluate("s().contacts[0].message") == 'Проверка формы'
        assert not errors, errors
        print(f'PASS {width}x{height}: карточки, поиск, переключение формата и форма')
        page.close()
    browser.close()
