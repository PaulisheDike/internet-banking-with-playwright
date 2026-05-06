import pytest
from playwright.sync_api import expect


@pytest.mark.regression
class TestTransferPage:
    @pytest.fixture(autouse=True)
    def setup_login(self, login_page, app_config):
        """Pre-login for all transfer tests"""
        user = app_config["users"]["requester"]
        login_page.login(user["id"], user["pass"])
        login_page.enter_token(user["token"])

    def test_transfer_to_stanbic(self, transfer_page, app_config):
        acc = app_config["accounts"]["stanbic"]
        token = app_config["users"]["requester"]["token"]

        transfer_page.to_other_bank(100, acc, token)

        # Web-First Assertion replaces the 10s sleep
        expect(transfer_page.success_msg).to_contain_text("sent for approval")

    def test_transfer_to_other_bank(self, transfer_page, app_config):
        acc = app_config["accounts"]["other"]
        bank = app_config["banks"]["other_bank"]
        token = app_config["users"]["requester"]["token"]

        transfer_page.to_other_bank(100, acc, bank, token)
        expect(transfer_page.success_msg).to_be_visible()