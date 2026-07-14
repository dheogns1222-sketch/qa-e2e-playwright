"""상품 목록(인벤토리) 페이지 객체."""

from __future__ import annotations

from playwright.sync_api import Locator

from saucedemo_e2e.pages.base_page import BasePage
from saucedemo_e2e.utils.helpers import parse_price, slugify_product_name


class InventoryPage(BasePage):
    """로그인 직후 진입하는 상품 목록 화면 (/inventory.html)."""

    path = "/inventory.html"

    #: 정렬 셀렉트 박스의 option value
    SORT_NAME_ASC = "az"
    SORT_NAME_DESC = "za"
    SORT_PRICE_ASC = "lohi"
    SORT_PRICE_DESC = "hilo"

    # ------------------------------------------------------------------ #
    # 로케이터
    # ------------------------------------------------------------------ #
    @property
    def inventory_items(self) -> Locator:
        return self.page.locator(".inventory_item")

    @property
    def item_names(self) -> Locator:
        return self.page.locator(".inventory_item_name")

    @property
    def item_prices(self) -> Locator:
        return self.page.locator(".inventory_item_price")

    @property
    def sort_select(self) -> Locator:
        return self.page.locator(".product_sort_container")

    # ------------------------------------------------------------------ #
    # 조회
    # ------------------------------------------------------------------ #
    def visible_item_names(self) -> list[str]:
        """화면에 표시된 상품명 목록(표시 순서 그대로)."""
        return self.item_names.all_inner_texts()

    def visible_item_prices(self) -> list[float]:
        """화면에 표시된 가격 목록(표시 순서 그대로, float 변환)."""
        return [parse_price(text) for text in self.item_prices.all_inner_texts()]

    # ------------------------------------------------------------------ #
    # 동작
    # ------------------------------------------------------------------ #
    def sort_by(self, option_value: str) -> None:
        """정렬 옵션을 선택한다 (SORT_* 상수 사용)."""
        self.sort_select.select_option(option_value)

    def add_to_cart(self, product_name: str) -> None:
        """상품명을 받아 해당 상품의 'Add to cart' 버튼을 누른다."""
        slug = slugify_product_name(product_name)
        self.page.locator(f"[data-test='add-to-cart-{slug}']").click()

    def remove_from_cart(self, product_name: str) -> None:
        """상품명을 받아 해당 상품의 'Remove' 버튼을 누른다."""
        slug = slugify_product_name(product_name)
        self.page.locator(f"[data-test='remove-{slug}']").click()
