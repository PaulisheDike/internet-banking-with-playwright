import re

import pytest
from playwright.sync_api import expect

# To run on BrowserStack
# pytest --env bstack

# To run locally
# pytest --env local

class TestLoginPage:
    def test_valid_login(self, login_page, app_config):
        user = app_config["users"]["requester"]
        login_page.login(user["id"], user["pass"])
        # Assertion: Check for 2FA header visibility
        # expect(login_page.confirm_login_header).to_be_visible()

        login_page.enter_token(user["token"])
        # Assertion: Verify landing on dashboard
        # expect(login_page.page).to_have_url(re.compile(r".*home"))

    def test_invalid_password(self, login_page, app_config):
        user = app_config["users"]["requester"]
        login_page.login(user["id"], "WrongPass123")
        login_page.enter_token(user['token'])

        # Verify error message is visible without using time.sleep
        expect(login_page.invalid_login_msg).to_be_visible()

    def test_invalid_userid(self, login_page, app_config):
        user = app_config["users"]["requester"]
        login_page.login("asdfdsfdad", user["pass"])
        login_page.enter_token(user['token'])

        # Verify error message is visible without using time.sleep
        expect(login_page.invalid_login_msg).to_be_visible()

    def test_invalid_userid_and_password(self, login_page, app_config):
        user = app_config["users"]["requester"]
        login_page.login("asdfdsfdad", "kdslfjdffd")
        login_page.enter_token(user['token'])

        # Verify error message is visible without using time.sleep
        expect(login_page.invalid_login_msg).to_be_visible()

    def test_invalid_token(self, login_page, app_config):
        user = app_config["users"]["requester"]
        login_page.login(user["id"], user["pass"])
        login_page.enter_token("111122")

        # Verify error message is visible without using time.sleep
        # expect(login_page.invalid_token_msg).to_be_visible(timeout=10000)

        try:
            # Check if the message is visible
            expect(login_page.invalid_token_msg).to_be_visible(timeout=10000)
        except AssertionError:
            # If it fails, take a screenshot and save the HTML to a file
            login_page.page.screenshot(path="token_error_debug.png")
            with open("debug_page_source.html", "w", encoding="utf-8") as f:
                f.write(login_page.page.content())
            raise

