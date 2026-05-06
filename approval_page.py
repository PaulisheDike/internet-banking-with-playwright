from playwright.sync_api import Page, expect
from .base_page import BasePage


class ApprovalPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        # Locators using Roles and Text for stability
        # self.approval_sidebar = page.get_by_text("Approvals", exact=False)
        # To this (using the sidebar container to be specific):
        # self.approval_sidebar = page.locator("#single-spa-application\\:@stanbic\\/sidebar").get_by_text("Approvals")
        self.approval_sidebar = page.locator("nav, .sidebar, aside").get_by_text("Approvals").first
        self.transactions_dropdown = page.locator("#view0")
        self.approve_btn = page.get_by_role("paragraph").filter(has_text="Approve")
        self.reject_btn = page.get_by_role("paragraph").filter(has_text="Reject")
        self.continue_btn = page.get_by_role("button", name="CONTINUE")
        self.reject_reason_input = page.locator("textarea[name='reject']")

        # Loader locator (defined in BasePage but used here)
        self.loader = page.locator(".mat-spinner, .loading-overlay")

    def approve_transaction(self):
        """Workflow to approve a pending banking transaction."""
        self.approval_sidebar.click()
        self.wait_for_loader()

        self.transactions_dropdown.click()
        self.approve_btn.click()

        # Playwright automatically waits for the modal/button to be actionable
        self.continue_btn.click()

    def reject_transaction(self, reason: str):
        """Workflow to reject a transaction with a mandatory reason."""
        self.approval_sidebar.click()
        self.wait_for_loader()

        self.transactions_dropdown.click()
        self.reject_btn.click()

        # Fill the reason - Playwright handles the focus and Angular events
        self.reject_reason_input.fill(reason)
        self.continue_btn.click()