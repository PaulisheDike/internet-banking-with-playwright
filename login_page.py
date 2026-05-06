# pages/login_page.py
import re

from playwright.sync_api import Page, expect
from .base_page import BasePage

class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        # Using Role and Placeholder (The Playwright way)
        self.id_input = page.get_by_placeholder("Internet Banking ID", exact=False)
        # self.id_input = page.locator('input[name="userId"]')
        self.password_input = page.get_by_placeholder("Password")
        self.login_btn = page.get_by_role("button", name="Login")
        # self.token_radio = page.get_by_text("Token", exact=False)
        self.token_radio = page.locator("label").filter(has_text="Token")
        # self.token_input = page.get_by_role("textbox").and_(page.get_by_placeholder("digits"))
        # page.locator("label").filter(has_text="Token").click()
        self.token_input = page.get_by_placeholder("Enter 6 digits", exact=False)
        self.confirm_btn = page.locator("#confirm-otp")
        self.invalid_login_msg = page.locator("strong").filter(has_text=re.compile("ncorrect"))
        self.invalid_token_msg = page.get_by_text(re.compile(r"Invalid token", re.IGNORECASE))
        self.confirm_login_header = page.get_by_role("heading", name="Confirm Login")

    def login(self, user_id, password):
        # 1. Wait for the URL to arrive
        self.page.wait_for_url("**/auth/login", timeout=20000)

        # 2. DO NOT use networkidle. Instead, wait for the 'body' to be ready.
        self.page.wait_for_selector("body", state="visible")

        # 3. Defensive Locator: Banks often change 'name' or 'id'.
        # We'll try both common patterns.
        user_field = self.page.locator('input[name="userId"], input[placeholder*="ID"]').first

        # 4. Wait for it to be ATTACHED (in the code) then VISIBLE (on screen)
        user_field.wait_for(state="attached", timeout=15000)
        user_field.scroll_into_view_if_needed()

        # 5. Type with a delay. Fast 'fill' can trigger anti-bot blocks.
        user_field.press_sequentially(user_id, delay=50)

        pass_field = self.page.locator('input[type="password"]').first
        pass_field.press_sequentially(password, delay=50)

        # 6. The Click: Use 'force' to bypass any invisible 'loading' overlays
        self.login_btn.click(force=True)

        # Log the current URL for debugging
        # print(f"Current URL: {self.page.url}")
        # # Wait for the network to be idle to ensure the form is rendered
        # self.page.wait_for_load_state("networkidle")
        # self.id_input.wait_for(state="visible", timeout=15000)
        # self.id_input.clear()
        # self.id_input.fill(user_id)
        # self.password_input.fill(password)
        # self.login_btn.click()





    def enter_token(self, token):
        # 1. Wait for ANY element that signifies the 2FA page has loaded
        # Replace '.two-factor-container' with a real class/ID from your 2FA page
        # self.page.wait_for_selector("text=Select OTP Method", timeout=10000)

        # 2. Click the 'Token' radio button
        # Using 'has_text' ensures we don't click a random 'Token' word in a footer
        # self.page.locator("label").filter(has_text="Token").click()
        self.token_radio.click()

        # 3. Fill the input
        # token_field = self.page.get_by_placeholder("Enter 6 digits", exact=False)
        # token_field.fill(token)
        self.token_input.fill(token)

        # 4. Submit
        self.page.get_by_role("button", name="CONFIRM").click()  # Adjust name as needed