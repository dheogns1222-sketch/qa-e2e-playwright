"""pytest 공용 픽스처.

- pytest-playwright가 제공하는 page/context 픽스처를 프로젝트에 맞게 확장한다.
- 실패한 테스트는 자동으로 전체 페이지 스크린샷을 reports/screenshots/에 남긴다.
  (CI에서 artifact로 업로드되어 실패 원인 분석에 사용)
"""

from __future__ import annotations

import contextlib
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Page

from saucedemo_e2e.data.users import STANDARD_USER
from saucedemo_e2e.pages import CartPage, CheckoutPage, InventoryPage, LoginPage

SCREENSHOT_DIR = Path(__file__).resolve().parent.parent / "reports" / "screenshots"


# ---------------------------------------------------------------------------
# 브라우저 컨텍스트 설정
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    """모든 테스트가 동일한 뷰포트/로케일에서 돌도록 컨텍스트를 고정한다.

    해상도가 다르면 반응형 레이아웃 차이로 결과가 흔들릴 수 있어
    데스크톱 기준 해상도를 명시한다.
    """
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 800},
        "locale": "en-US",
    }


# ---------------------------------------------------------------------------
# 실패 시 스크린샷 자동 저장
# ---------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    """각 단계(setup/call/teardown)의 리포트를 item에 붙여 픽스처에서 참조 가능하게 한다."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(autouse=True)
def screenshot_on_failure(request: pytest.FixtureRequest):
    """테스트 본문(call)이 실패하면 전체 페이지 스크린샷을 저장한다.

    page를 인자로 받지 않는다. autouse라 모든 테스트에 붙는데, 인자로 받으면
    브라우저가 필요 없는 단위 테스트까지 브라우저를 띄우다 실패한다.
    """
    yield
    if "page" not in request.fixturenames:
        return
    rep_call = getattr(request.node, "rep_call", None)
    if rep_call is not None and rep_call.failed:
        page = request.getfixturevalue("page")
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = request.node.name.replace("[", "_").replace("]", "").replace("/", "_")
        target = SCREENSHOT_DIR / f"{safe_name}.png"
        # 스크린샷 저장 실패가 테스트 결과 자체를 바꾸면 안 되므로 억제한다
        with contextlib.suppress(Exception):
            page.screenshot(path=str(target), full_page=True)


# ---------------------------------------------------------------------------
# Page Object 픽스처
# ---------------------------------------------------------------------------
@pytest.fixture
def login_page(page: Page, base_url: str) -> LoginPage:
    return LoginPage(page, base_url)


@pytest.fixture
def inventory_page(page: Page, base_url: str) -> InventoryPage:
    return InventoryPage(page, base_url)


@pytest.fixture
def cart_page(page: Page, base_url: str) -> CartPage:
    return CartPage(page, base_url)


@pytest.fixture
def checkout_page(page: Page, base_url: str) -> CheckoutPage:
    return CheckoutPage(page, base_url)


@pytest.fixture
def logged_in(login_page: LoginPage) -> None:
    """standard_user로 로그인을 마친 상태를 만든다.

    로그인 자체를 검증하는 테스트(test_login.py)를 제외한
    모든 테스트의 사전 조건(precondition)으로 사용한다.
    """
    login_page.open()
    login_page.login_as(STANDARD_USER)
