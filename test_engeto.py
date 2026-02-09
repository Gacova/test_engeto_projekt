import re
import pytest
from playwright.sync_api import Page, sync_playwright, expect


BASE_URL = "https://engeto.cz/"


def accept_cookies_if_present(page: Page) -> None:
    """Klikne na cookies tlačítko, pokud se zobrazí."""
    try:
        btn = page.locator("#cookiescript_accept")
        if btn.is_visible():
            btn.click()
    except Exception:
        pass


@pytest.fixture(scope="session")
def browser_context():
    # headless=False = uvidíš okno prohlížeče
    # slow_mo=500 = zpomalí akce (v ms), aby to bylo "v reálu" vidět
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context()
        yield context
        browser.close()


@pytest.fixture
def page(browser_context):
    page = browser_context.new_page()
    page.goto(BASE_URL, wait_until="domcontentloaded")
    accept_cookies_if_present(page)
    yield page
    page.close()


def test_homepage_loads(page: Page) -> None:
    expect(page).to_have_url(re.compile(r"engeto\.cz", re.IGNORECASE))


def test_kurzy_link_navigates_to_courses(page: Page) -> None:
    kurzy_link = page.get_by_role("link", name=re.compile(r"^Kurzy$", re.IGNORECASE)).first
    expect(kurzy_link).to_be_visible()
    kurzy_link.click()

    expect(page).to_have_url(re.compile(r"prehled-kurzu", re.IGNORECASE))


def test_terminy_filter_box_visible(page: Page) -> None:
    page.goto("https://engeto.cz/terminy/", wait_until="domcontentloaded")
    accept_cookies_if_present(page)

    filter_box = page.locator(".block-dates-filter__desktop")
    expect(filter_box).to_be_visible()
