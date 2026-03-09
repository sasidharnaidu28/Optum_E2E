import os
from playwright.sync_api import Page
from dotenv import load_dotenv

load_dotenv()


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.base_url = os.getenv("BASE_URL")
        
        # Locators
        self.continue_healthsafe_button = page.locator("text=Continue with Healthsafe ID")
    
    def navigate(self):
        """Navigate to the welcome page"""
        self.page.goto(self.base_url, wait_until="domcontentloaded")
        self.page.wait_for_timeout(1000)  # Give page time to render
    
    def click_continue_healthsafe(self):
        """Click on Continue with Healthsafe ID button"""
        self.continue_healthsafe_button.click()
        # Wait for URL to change to Healthsafe ID page
        self.page.wait_for_url("**/oneapp/**", wait_until="domcontentloaded", timeout=30000)
