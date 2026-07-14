"""모든 Page Object의 공통 베이스.

설계 원칙:
- 테스트 코드에는 셀렉터가 등장하지 않는다. 셀렉터 변경 시 Page Object만 수정.
- 대기는 Playwright의 auto-wait(expect / locator 액션)에 위임한다. time.sleep 금지.
"""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class BasePage:
    """페이지 객체 공통 기능: 이동, 공용 헤더(장바구니 아이콘/배지) 접근."""

    #: 서브클래스가 정의하는 경로 (base_url 기준 상대 경로)
    path: str = "/"

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    # ------------------------------------------------------------------ #
    # 탐색
    # ------------------------------------------------------------------ #
    def open(self) -> None:
        """해당 페이지 URL로 직접 이동한다."""
        self.page.goto(f"{self.base_url}{self.path}")

    @property
    def url(self) -> str:
        return self.page.url

    # ------------------------------------------------------------------ #
    # 공용 헤더 (로그인 후 모든 페이지에 존재)
    # ------------------------------------------------------------------ #
    @property
    def cart_link(self) -> Locator:
        return self.page.locator(".shopping_cart_link")

    @property
    def cart_badge(self) -> Locator:
        """장바구니 아이콘 위 수량 배지. 카트가 비면 DOM에서 사라진다."""
        return self.page.locator(".shopping_cart_badge")

    def go_to_cart(self) -> None:
        self.cart_link.click()
