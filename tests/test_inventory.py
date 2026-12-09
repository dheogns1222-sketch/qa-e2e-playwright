"""상품 목록(인벤토리) 테스트.

정렬 4종은 같은 기능의 옵션별 동치 클래스이므로 parametrize로 묶고,
장바구니 배지는 상태전이(0 → 1 → 2 → 1)로 검증한다.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from saucedemo_e2e.pages import InventoryPage
from saucedemo_e2e.utils.helpers import is_sorted

#: SauceDemo 카탈로그의 고정 상품 수 (명세 기대값)
EXPECTED_ITEM_COUNT = 6

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@pytest.mark.smoke
def test_inventory_shows_all_products(logged_in: None, inventory_page: InventoryPage) -> None:
    """검증 의도: 로그인 직후 카탈로그 전 상품(6개)이 노출된다.

    설계 기법: 동치분할(정상 조회 클래스) — 상품 노출은 쇼핑 플로우의
    전제 조건이므로 smoke로 지정. 개수와 함께 각 상품의 이름/가격이
    비어 있지 않은지도 확인한다.
    """
    expect(inventory_page.inventory_items).to_have_count(EXPECTED_ITEM_COUNT)

    names = inventory_page.visible_item_names()
    prices = inventory_page.visible_item_prices()
    assert len(names) == EXPECTED_ITEM_COUNT, "상품명 개수가 카탈로그와 다릅니다"
    assert all(name.strip() for name in names), "빈 상품명이 존재합니다"
    assert all(price > 0 for price in prices), "0 이하 가격이 존재합니다"


@pytest.mark.regression
@pytest.mark.parametrize(
    ("option", "kind", "descending"),
    [
        pytest.param(InventoryPage.SORT_NAME_ASC, "name", False, id="name-a-to-z"),
        pytest.param(InventoryPage.SORT_NAME_DESC, "name", True, id="name-z-to-a"),
        pytest.param(InventoryPage.SORT_PRICE_ASC, "price", False, id="price-low-to-high"),
        pytest.param(InventoryPage.SORT_PRICE_DESC, "price", True, id="price-high-to-low"),
    ],
)
def test_sort_orders_products_correctly(
    logged_in: None,
    inventory_page: InventoryPage,
    option: str,
    kind: str,
    descending: bool,
) -> None:
    """검증 의도: 정렬 옵션 선택 시 상품이 해당 기준으로 재배열된다.

    설계 기법: 동치분할 — 정렬 옵션 4종(이름 오름/내림, 가격 오름/내림)은
    같은 기능의 서로 다른 동치 클래스이므로 parametrize로 전수 검증한다.
    특정 결과 스냅샷이 아니라 '정렬 불변식(단조성)'을 검증해
    상품 데이터가 바뀌어도 깨지지 않는 테스트로 설계했다.
    """
    inventory_page.sort_by(option)

    if kind == "name":
        values: list[str] | list[float] = inventory_page.visible_item_names()
    else:
        values = inventory_page.visible_item_prices()

    assert len(values) == EXPECTED_ITEM_COUNT
    assert is_sorted(values, descending=descending), (
        f"{option} 정렬 결과가 기대 순서가 아닙니다: {values}"
    )


@pytest.mark.regression
def test_add_to_cart_updates_badge(logged_in: None, inventory_page: InventoryPage) -> None:
    """검증 의도: 상품 담기/빼기에 따라 장바구니 배지가 정확히 증감한다.

    설계 기법: 상태전이 — 배지 없음(0) → 1 → 2 → 1 전이를 순서대로 검증.
    특히 '0개일 때 배지 자체가 사라지는' 경계 상태를 함께 확인한다.
    """
    # 초기 상태: 배지 없음
    expect(inventory_page.cart_badge).not_to_be_attached()

    inventory_page.add_to_cart(BACKPACK)
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.add_to_cart(BIKE_LIGHT)
    expect(inventory_page.cart_badge).to_have_text("2")

    inventory_page.remove_from_cart(BACKPACK)
    expect(inventory_page.cart_badge).to_have_text("1")


@pytest.mark.regression
def test_add_button_toggles_to_remove(logged_in: None, inventory_page: InventoryPage) -> None:
    """검증 의도: 담은 상품의 버튼이 'Add to cart' → 'Remove'로 토글된다.

    설계 기법: 상태전이 — 버튼 라벨은 상품의 담김 상태를 나타내는 UI 상태.
    담기/빼기 후 라벨이 정확히 되돌아오는지(가역성)까지 확인한다.
    """
    add_button = inventory_page.page.locator("[data-test='add-to-cart-sauce-labs-backpack']")
    remove_button = inventory_page.page.locator("[data-test='remove-sauce-labs-backpack']")

    expect(add_button).to_be_visible()

    inventory_page.add_to_cart(BACKPACK)
    expect(remove_button).to_be_visible()
    expect(add_button).not_to_be_attached()

    inventory_page.remove_from_cart(BACKPACK)
    expect(add_button).to_be_visible()
    expect(remove_button).not_to_be_attached()
