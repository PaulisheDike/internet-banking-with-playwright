import pytest
from playwright.sync_api import expect


class TestApprovalPage:
    def test_approve_transaction_workflow(self, login_page, approval_page, app_config):
        approver = app_config["users"]["approver"]

        # 1. Login as Approver
        login_page.login(approver["id"], approver["pass"])
        login_page.enter_token(approver["token"])

        # 2. Action
        approval_page.approve_transaction()

        # 3. Assertion: Verify success toast/message
        expect(approval_page.page.get_by_text("Approved successfully")).to_be_visible()