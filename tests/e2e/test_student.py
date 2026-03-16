import pytest
from playwright.sync_api import expect


def test_page_loads(student_page):
    """Тест: страница загружается и отображает заголовок"""
    # Проверяем наличие ключевых элементов
    expect(student_page.locator('.expression')).to_be_visible()
    expect(student_page.locator('.number-filters')).to_be_visible()
    expect(student_page.locator('.options-section')).to_be_visible()


def test_filter_buttons(student_page):
    """Тест: кнопки фильтров работают"""
    # Находим кнопку с числом 5
    btn_5 = student_page.locator('.filter-btn[data-number="5"]')
    
    # Проверяем, что она не активна изначально
    expect(btn_5).not_to_have_class('active')
    
    # Кликаем по кнопке
    btn_5.click()
    
    # Проверяем, что она стала активной
    expect(btn_5).to_have_class('active')


def test_example_generation(student_page):
    """Тест: пример генерируется и отображается"""
    # Проверяем, что выражение содержит знак умножения
    expression = student_page.locator('.expression')
    expect(expression).to_contain_text('×')
    expect(expression).to_contain_text('=')


def test_options_displayed(student_page):
    """Тест: отображаются 7 вариантов ответа"""
    # Проверяем, что есть 7 кнопок с вариантами
    options = student_page.locator('.option-btn')
    expect(options).to_have_count(7)


def test_select_option(student_page):
    """Тест: можно выбрать вариант ответа"""
    # Выбираем первый вариант
    first_option = student_page.locator('.option-btn').first
    first_option.click()
    
    # Проверяем, что кнопка стала выбранной
    expect(first_option).to_have_class('selected')
    
    # Проверяем, что кнопка "Ответ" активна
    expect(student_page.locator('#submit-btn')).not_to_be_disabled()


def test_submit_answer(student_page):
    """Тест: отправка ответа"""
    # Выбираем первый вариант и отправляем
    student_page.locator('.option-btn').first.click()
    student_page.locator('#submit-btn').click()
    
    # Ждём появления результата
    student_page.wait_for_timeout(500)
    
    # Проверяем, что отображается результат (✅ или ❌)
    result_display = student_page.locator('#result-display')
    expect(result_display).to_be_visible()


def test_timer_toggle(student_page):
    """Тест: переключение таймера"""
    # Включаем таймер
    timer_checkbox = student_page.locator('#timer-enabled')
    timer_checkbox.click()
    
    # Проверяем, что появились настройки таймера
    expect(student_page.locator('#timer-controls')).to_be_visible()
    expect(student_page.locator('#timer-display')).to_be_visible()


def test_streak_counter(student_page):
    """Тест: счётчик серии отображается"""
    streak_element = student_page.locator('#streak-count')
    expect(streak_element).to_be_visible()
    expect(streak_element).to_have_text('0')


def test_navigation_to_parent(student_page):
    """Тест: ссылка на панель родителя"""
    parent_link = student_page.locator('.parent-link a')
    expect(parent_link).to_be_visible()
    expect(parent_link).to_have_attribute('href', '/parent')