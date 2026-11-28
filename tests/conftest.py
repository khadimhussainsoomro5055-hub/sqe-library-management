import os
import threading

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from werkzeug.serving import make_server

from pages.catalog_page import CatalogPage
from src.webapp import create_app


@pytest.fixture(scope="session")
def api_url():
    url = os.getenv("LIBRARYHUB_API_URL", "http://127.0.0.1:8080").rstrip("/")
    try:
        response = requests.get(f"{url}/books", timeout=3)
        response.raise_for_status()
    except requests.RequestException as error:
        pytest.fail(
            f"LibraryHub API is not available at {url}. "
            "Start it from libraryhub-api-java with mvn spring-boot:run. "
            f"Details: {error}"
        )
    return url


@pytest.fixture(scope="session")
def web_url(api_url, monkeypatch_session):
    monkeypatch_session.setenv("LIBRARYHUB_API_URL", api_url)
    server = make_server("127.0.0.1", 0, create_app())
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{server.server_port}"

    server.shutdown()
    thread.join(timeout=3)


@pytest.fixture(scope="session")
def monkeypatch_session():
    patch = pytest.MonkeyPatch()
    yield patch
    patch.undo()


@pytest.fixture
def driver():
    options = Options()
    if os.getenv("HEADLESS", "true").lower() not in {"0", "false", "no"}:
        options.add_argument("--headless=new")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1440,1000")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(0)

    yield browser

    browser.quit()


@pytest.fixture
def catalog_page(driver, web_url):
    page = CatalogPage(driver, web_url)
    page.open()
    return page
