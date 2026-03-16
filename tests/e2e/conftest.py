import pytest
from playwright.sync_api import sync_playwright
import subprocess
import time
import os
import signal


@pytest.fixture(scope="session")
def server():
    """Запускает FastAPI сервер для тестов"""
    # Запускаем сервер
    backend_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend")
    process = subprocess.Popen(
        ["python", "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=backend_path,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Ждём запуска сервера
    time.sleep(3)
    
    yield "http://127.0.0.1:8000"
    
    # Останавливаем сервер
    if os.name == 'nt':
        os.kill(process.pid, signal.CTRL_BREAK_EVENT)
    else:
        process.terminate()
    process.wait()


@pytest.fixture
def page():
    """Создаёт новую страницу браузера для каждого теста"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        yield page
        browser.close()


@pytest.fixture
def student_page(page, server):
    """Открывает страницу ученика"""
    page.goto(f"{server}/")
    return page


@pytest.fixture
def parent_page(page, server):
    """Открывает панель родителя"""
    page.goto(f"{server}/parent")
    return page