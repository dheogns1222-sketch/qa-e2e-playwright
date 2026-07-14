"""체크아웃(3단계) 페이지 객체.

SauceDemo 체크아웃은 상태전이 구조다:
    cart → step-one(배송 정보) → step-two(주문 요약) → complete(완료)
"""

from __future__ import annotations

from playwright.sync_api import Locator

from saucedemo_e2e.pages.base_page import BasePage
from saucedemo_e2e.utils.helpers import parse_price


class CheckoutPage(BasePage):
    """체크아웃 3단계 화면을 하나의 객체로 다룬다."""

    path = "/checkout-step-one.html"

    STEP_ONE_URL = "/checkout-step-one.html"
    STEP_TWO_URL = "/checkout-step-two.html"
    COMPLETE_URL = "/checkout-complete.html"

    # ------------------------------------------------------------------ #
    # Step One: 배송 정보 입력
    # ------------------------------------------------------------------ #
    @property
    def first_name_input(self) -> Locator:
        return self.page.locator("[data-test='firstName']")

    @property
    def last_name_input(self) -> Locator:
        return self.page.locator("[data-test='lastName']")

    @property
    def postal_code_input(self) -> Locator:
        return self.page.locator("[data-test='postalCode']")

    @property
    def continue_button(self) -> Locator:
        return self.page.locator("[data-test='continue']")

    @property
    def cancel_button(self) -> Locator:
        return self.page.locator("[data-test='cancel']")

    @property
    def error_message(self) -> Locator:
        """입력 검증 실패 시 노출되는 배너."""
        return self.page.locator("[data-test='error']")

    def fill_shipping_info(self, first_name: str, last_name: str, postal_code: str) -> None:
        """배송 정보 3개 필드를 입력한다. 빈 문자열도 그대로 전달(경계값 테스트용)."""
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.postal_code_input.fill(postal_code)

    def submit_shipping_info(self) -> None:
        self.continue_button.click()

    # ------------------------------------------------------------------ #
    # Step Two: 주문 요약
    # ------------------------------------------------------------------ #
    @property
    def summary_items(self) -> Locator:
        return self.page.locator(".cart_item")

    @property
    def subtotal_label(self) -> Locator:
        return self.page.locator(".summary_subtotal_label")

    @property
    def tax_label(self) -> Locator:
        return self.page.locator(".summary_tax_label")

    @property
    def total_label(self) -> Locator:
        return self.page.locator(".summary_total_label")

    @property
    def finish_button(self) -> Locator:
        return self.page.locator("[data-test='finish']")

    def subtotal(self) -> float:
        """'Item total: $29.99' → 29.99"""
        return parse_price(self.subtotal_label.inner_text())

    def tax(self) -> float:
        """'Tax: $2.40' → 2.40"""
        return parse_price(self.tax_label.inner_text())

    def total(self) -> float:
        """'Total: $32.39' → 32.39"""
        return parse_price(self.total_label.inner_text())

    def finish(self) -> None:
        self.finish_button.click()

    # ------------------------------------------------------------------ #
    # Complete: 주문 완료
    # ------------------------------------------------------------------ #
    @property
    def complete_header(self) -> Locator:
        return self.page.locator(".complete-header")

    @property
    def back_home_button(self) -> Locator:
        return self.page.locator("[data-test='back-to-products']")
