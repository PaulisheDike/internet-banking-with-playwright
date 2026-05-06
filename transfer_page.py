# pages/transfer_page.py
from playwright.sync_api import Page, expect
from .base_page import BasePage


class TransferPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.transfer_sidebar = page.get_by_text("Transfers")
        self.to_other_bank = page.get_by_role("listitem").filter(has_text="Other Bank")
        self.acc_to_debit = page.locator("#account")
        self.amount_input = page.get_by_placeholder("Amount")
        self.recipient_acc = page.locator("input[formcontrolname='recepient-account']")
        self.next_btn = page.get_by_role("button", name="NEXT")

    def transfer_to_other_bank(self, amount, acc_no, bank_name):
        self.transfer_sidebar.click()
        self.to_other_bank.click()
        self.wait_for_loader()

        # Data entry
        self.acc_to_debit.click()
        self.page.get_by_text("Available Balance").first.click()

        self.amount_input.fill(str(amount))
        self.recipient_acc.fill(acc_no)

        # Bank Selection Popup logic
        self.page.get_by_role("button", name="Recipient Bank").click()
        # Dynamically find bank in the modal
        self.page.locator("mat-dialog-container").get_by_text(bank_name).click()

        # Instead of sleep(10), we wait for the Next button to be enabled
        expect(self.next_btn).to_be_enabled()
        self.next_btn.click()