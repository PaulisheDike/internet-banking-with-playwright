# pages/base_page.py
from playwright.sync_api import Page, Locator, expect

class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.loader = page.locator(".mat-spinner, .loading-overlay")

    def navigate(self, url: str):
        self.page.goto(url, wait_until="domcontentloaded", timeout=60000)

    def wait_for_loader(self):
        """Standardizes loader disappearance across the bank portal."""
        # We wait for 'hidden' state. Playwright handles the timeout automatically.
        self.loader.wait_for(state="hidden")

    def click_and_wait(self, locator: Locator):
        """Optimized click that waits for actionability."""
        self.wait_for_loader()
        locator.click()

    def fill_and_validate(self, locator: Locator, text: str):
        """Fills and triggers Angular events automatically."""
        locator.fill(text)
        # Playwright's .fill() already triggers input/change events for Angular