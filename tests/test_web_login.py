import os
import sys
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from Pages.Login.LoginPage import LoginPage

load_dotenv()


@pytest.fixture(scope="function")
def page(browser):
    page = browser.new_page()
    yield page
    page.close()


def test_navigate_to_welcome_page(page: Page):
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.click_continue_healthsafe()
    
    healthsafe_url = os.getenv("HEALTHSAFE_ID_URL")
    expect(page).to_have_url(healthsafe_url)
