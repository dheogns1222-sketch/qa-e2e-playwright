"""체크아웃 E2E 테스트.

체크아웃은 cart → step-one → step-two → complete 로 이어지는
상태전이 머신이다. 정상 전이(happy path) 1개 + 각 전이의 가드 조건
(필수 입력, 취소, 빈 카트)을 검증한다.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from saucedemo_e2e.data.users import (
    ERROR_FIRST_NAME_REQUIRED,
    ERROR_LAST_NAME_REQUIRED,
    ERROR_POSTAL_CODE_REQUIRED,
    VALID_SHIPPING,
)
from saucedemo_e2e.pages import CartPage, CheckoutPage, InventoryPage

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@pytest.mark.smoke
def test_full_checkout_flow(
    logged_in: None,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_page: CheckoutPage,
) -> None:
    """검증 의도: 담기 → 배송정보 → 요약 → 주문완료까지 전체 구매 여정이 끝난다.

    설계 기법: 상태전이(정상 경로 전수 통과) — 유스케이스 기반 E2E 시나리오.
    각 단계 진입을 URL로 확인해 '어느 전이에서 끊겼는지'가 실패 메시지에
    바로 드러나도록 설계했다. 커머스의 최우선 smoke 시나리오.
    """
    base = checkout_page.base_url

    inventory_page.add_to_cart(BACKPACK)
    inventory_page.go_to_cart()

    cart_page.start_checkout()
    expect(checkout_page.page).to_have_url(f"{base}{CheckoutPage.STEP_ONE_URL}")

    checkout_page.fill_shipping_info(
        VALID_SHIPPING.first_name, VALID_SHIPPING.last_name, VALID_SHIPPING.postal_code
    )
    checkout_page.submit_shipping_info()
    expect(checkout_page.page).to_have_url(f"{base}{CheckoutPage.STEP_TWO_URL}")

    expect(checkout_page.summary_items).to_have_count(1)
    checkout_page.finish()

    expect(checkout_page.page).to_have_url(f"{base}{CheckoutPage.COMPLETE_URL}")
    expect(checkout_page.complete_header).to_have_text("Thank you for your order!")
    # 주문 완료 후 장바구니는 비워져야 한다 (사후 조건)
    expect(checkout_page.cart_badge).not_to_be_attached()


@pytest.mark.regression
def test_order_summary_total_is_consistent(
    logged_in: None,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_page: CheckoutPage,
) -> None:
    """검증 의도: 주문 요약의 소계가 상품 가격 합과 일치하고, 총액 = 소계 + 세금이다.

    설계 기법: 동치분할(계산 로직 정상 클래스) + 데이터 대조 검증.
    UI에 보이는 숫자를 그대로 믿지 않고, 인벤토리에서 수집한 가격으로
    직접 재계산해 대조한다 — 수동 QA에서 하던 '전표 대사'의 자동화.
    """
    prices: dict[str, float] = dict(
        zip(
            inventory_page.visible_item_names(),
            inventory_page.visible_item_prices(),
            strict=True,  # 이름/가격 개수 불일치는 그 자체가 렌더링 결함
        )
    )
    expected_subtotal = round(prices[BACKPACK] + prices[BIKE_LIGHT], 2)

    inventory_page.add_to_cart(BACKPACK)
    inventory_page.add_to_cart(BIKE_LIGHT)
    inventory_page.go_to_cart()
    cart_page.start_checkout()
    checkout_page.fill_shipping_info(
        VALID_SHIPPING.first_name, VALID_SHIPPING.last_name, VALID_SHIPPING.postal_code
    )
    checkout_page.submit_shipping_info()

    subtotal = checkout_page.subtotal()
    tax = checkout_page.tax()
    total = checkout_page.total()

    assert subtotal == pytest.approx(expected_subtotal), (
        f"소계 불일치: 화면 {subtotal} vs 재계산 {expected_subtotal}"
    )
    assert total == pytest.approx(round(subtotal + tax, 2)), (
        f"총액 불일치: {subtotal} + {tax} != {total}"
    )


@pytest.mark.regression
@pytest.mark.parametrize(
    ("first_name", "last_name", "postal_code", "expected_error"),
    [
        pytest.param("", "Oh", "04524", ERROR_FIRST_NAME_REQUIRED, id="empty-first-name"),
        pytest.param("Daehun", "", "04524", ERROR_LAST_NAME_REQUIRED, id="empty-last-name"),
        pytest.param("Daehun", "Oh", "", ERROR_POSTAL_CODE_REQUIRED, id="empty-postal-code"),
    ],
)
def test_checkout_requires_all_shipping_fields(
    logged_in: None,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_page: CheckoutPage,
    first_name: str,
    last_name: str,
    postal_code: str,
    expected_error: str,
) -> None:
    """검증 의도: 배송 정보 필수 필드가 하나라도 비면 다음 단계로 진행할 수 없다.

    설계 기법: 경계값 분석(각 필드의 빈 문자열 경계) + 동치분할 —
    필드별 무효 클래스를 parametrize로 각각 격리 검증한다.
    에러 발생 후 URL이 step-one에 머무는지(전이 차단)도 함께 확인한다.
    """
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.go_to_cart()
    cart_page.start_checkout()

    checkout_page.fill_shipping_info(first_name, last_name, postal_code)
    checkout_page.submit_shipping_info()

    expect(checkout_page.error_message).to_contain_text(expected_error)
    expect(checkout_page.page).to_have_url(
        f"{checkout_page.base_url}{CheckoutPage.STEP_ONE_URL}"
    )


@pytest.mark.regression
def test_cancel_returns_to_cart_with_items_kept(
    logged_in: None,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_page: CheckoutPage,
) -> None:
    """검증 의도: 배송 정보 단계에서 Cancel 시 직전 상태(장바구니)로 복귀하고 상품이 유지된다.

    설계 기법: 상태전이(역방향 전이) — step-one의 Cancel은 진입 직전 상태인
    cart로 되돌아가는 전이다(inventory가 아님 — 실제 동작 확인으로 명세화).
    전이 취소 시 담긴 상품이 보존되는지가 핵심 — 취소했는데 카트가 비면
    사용자 이탈로 직결되는 결함이다.
    """
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.go_to_cart()
    cart_page.start_checkout()

    checkout_page.cancel_button.click()

    expect(cart_page.page).to_have_url(f"{cart_page.base_url}{CartPage.path}")
    expect(cart_page.cart_items).to_have_count(1)
    expect(cart_page.cart_badge).to_have_text("1")


@pytest.mark.regression
def test_empty_cart_checkout_is_not_blocked_known_gap(
    logged_in: None,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_page: CheckoutPage,
) -> None:
    """검증 의도: 빈 카트로도 체크아웃 진입이 '허용되는' 현재 동작을 문서화한다.

    설계 기법: 경계값 분석(상품 수 0 경계) + 결함 문서화 테스트.
    일반 커머스 명세라면 빈 카트 체크아웃은 차단되어야 하나, SauceDemo는
    막지 않는다(알려진 명세 공백). 이 테스트는 현재 동작을 고정해 두어
    '동작이 바뀌면 즉시 감지'하도록 한다 — 수동 QA라면 결함 리포트를
    올렸을 시나리오임을 테스트 코드로 남긴 것.
    """
    inventory_page.go_to_cart()
    expect(cart_page.cart_items).to_have_count(0)

    cart_page.start_checkout()

    # 현재 동작: 차단 없이 step-one으로 전이된다 (이상적 명세와 다름)
    expect(checkout_page.page).to_have_url(
        f"{checkout_page.base_url}{CheckoutPage.STEP_ONE_URL}"
    )
