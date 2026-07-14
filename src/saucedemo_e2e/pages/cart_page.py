"""장바구니 페이지 객체."""

from __future__ import annotations

from playwright.sync_api import Locator

from saucedemo_e2e.pages.base_page import BasePage
from saucedemo_e2e.utils.helpers import slugify_product_name


class CartPage(BasePage):
    """장바구니 화면 (/cart.html)."""

    path = "/cart.html"

    # ------------------------------------------------------------------ #
    # 로케이터
    # ------------------------------------------------------------------ #
    @property
    def cart_items(self) -> Locator:
        return self.page.locator(".cart_item")

    @property
    def item_names(self) -> Locator:
        return self.page.locator(".inventory_item_name")

    @property
    def checkout_button(self) -> Locator:
        return self.page.locator("[data-test='checkout']")

    @property
    def continue_shopping_button(self) -> Locator:
        return self.page.locator("[data-test='continue-shopping']")

    # ------------------------------------------------------------------ #
    # 조회
    # ------------------------------------------------------------------ #
    def visible_item_names(self) -> list[str]:
        """장바구니에 담긴 상품명 목록."""
        return self.item_names.all_inner_texts()

    # ------------------------------------------------------------------ #
    # 동작
    # ------------------------------------------------------------------ #
    def remove_item(self, product_name: str) -> None:
        """장바구니에서 특정 상품을 제거한다."""
        slug = slugify_product_name(product_name)
        self.page.locator(f"[data-test='remove-{slug}']").click()

    def start_checkout(self) -> None:
        self.checkout_button.click()

    def continue_shopping(self) -> None:
        self.continue_shopping_button.click()
