"""장바구니 테스트.

장바구니는 '담김 상태'를 페이지 이동 간에 유지해야 하는 상태 저장소다.
추가/제거 전이와 상태 지속성(persistence)을 중심으로 검증한다.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from saucedemo_e2e.pages import CartPage, InventoryPage

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
ONESIE = "Sauce Labs Onesie"


@pytest.mark.smoke
def test_added_item_appears_in_cart(
    logged_in: None, inventory_page: InventoryPage, cart_page: CartPage
) -> None:
    """검증 의도: 인벤토리에서 담은 상품이 장바구니 페이지에 그대로 표시된다.

    설계 기법: 상태전이(담기 → 장바구니 조회) — 화면 간 데이터 일관성 검증.
    '배지 숫자'만 보는 것이 아니라 장바구니 페이지의 실제 상품명까지
    대조해야 담기 기능이 끝까지 동작했다고 말할 수 있다.
    """
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.go_to_cart()

    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.visible_item_names() == [BACKPACK]


@pytest.mark.regression
def test_multiple_items_all_listed(
    logged_in: None, inventory_page: InventoryPage, cart_page: CartPage
) -> None:
    """검증 의도: 여러 상품을 담으면 전부 누락 없이 장바구니에 나열된다.

    설계 기법: 동치분할 — '1개 담기'와 '여러 개 담기'는 다른 동치 클래스다
    (수량 집계·목록 렌더링 로직이 달라질 수 있음). 3개 담아 대표 검증한다.
    """
    for name in (BACKPACK, BIKE_LIGHT, ONESIE):
        inventory_page.add_to_cart(name)

    inventory_page.go_to_cart()

    expect(cart_page.cart_items).to_have_count(3)
    assert set(cart_page.visible_item_names()) == {BACKPACK, BIKE_LIGHT, ONESIE}


@pytest.mark.regression
def test_remove_item_from_cart_page(
    logged_in: None, inventory_page: InventoryPage, cart_page: CartPage
) -> None:
    """검증 의도: 장바구니 페이지에서 Remove 시 해당 상품만 제거된다.

    설계 기법: 상태전이(2개 → 1개) — 제거 대상이 아닌 상품은 남아 있어야
    한다는 '부분 제거' 정확성을 검증. 배지 숫자도 함께 갱신되는지 확인한다.
    """
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.add_to_cart(BIKE_LIGHT)
    inventory_page.go_to_cart()

    cart_page.remove_item(BACKPACK)

    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.visible_item_names() == [BIKE_LIGHT]
    expect(cart_page.cart_badge).to_have_text("1")


@pytest.mark.regression
def test_remove_last_item_empties_cart(
    logged_in: None, inventory_page: InventoryPage, cart_page: CartPage
) -> None:
    """검증 의도: 마지막 상품 제거 시 장바구니가 완전히 비고 배지가 사라진다.

    설계 기법: 경계값 분석 — 수량 1 → 0 은 '비어 있음' 경계 상태.
    배지가 '0'으로 표시되는 게 아니라 DOM에서 제거되는 사양까지 확인한다.
    """
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.go_to_cart()

    cart_page.remove_item(BACKPACK)

    expect(cart_page.cart_items).to_have_count(0)
    expect(cart_page.cart_badge).not_to_be_attached()


@pytest.mark.regression
def test_cart_persists_across_navigation(
    logged_in: None, inventory_page: InventoryPage, cart_page: CartPage
) -> None:
    """검증 의도: 장바구니 상태가 페이지 이동 후에도 유지된다.

    설계 기법: 상태전이 — 담기 → 장바구니 → Continue Shopping → 재방문
    경로를 왕복해도 담김 상태가 보존되는지 검증. 상태 유실은 실제 커머스에서
    매출에 직결되는 결함 유형이라 회귀 스위트에 포함했다.
    """
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.go_to_cart()
    expect(cart_page.cart_items).to_have_count(1)

    cart_page.continue_shopping()
    expect(inventory_page.page).to_have_url(f"{inventory_page.base_url}/inventory.html")
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.go_to_cart()
    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.visible_item_names() == [BACKPACK]
