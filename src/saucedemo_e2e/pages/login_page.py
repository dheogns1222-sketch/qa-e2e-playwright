"""로그인 페이지 객체."""

from __future__ import annotations

from playwright.sync_api import Locator

from saucedemo_e2e.data.users import User
from saucedemo_e2e.pages.base_page import BasePage


class LoginPage(BasePage):
    """https://www.saucedemo.com/ 로그인 화면."""

    path = "/"

    # ------------------------------------------------------------------ #
    # 로케이터
    # ------------------------------------------------------------------ #
    @property
    def username_input(self) -> Locator:
        return self.page.locator("#user-name")

    @property
    def password_input(self) -> Locator:
        return self.page.locator("#password")

    @property
    def login_button(self) -> Locator:
        return self.page.locator("#login-button")

    @property
    def error_message(self) -> Locator:
        """로그인 실패 시 노출되는 배너. 성공 시에는 DOM에 없다."""
        return self.page.locator("[data-test='error']")

    # ------------------------------------------------------------------ #
    # 동작
    # ------------------------------------------------------------------ #
    def login(self, username: str, password: str) -> None:
        """아이디/비밀번호를 입력하고 로그인 버튼을 누른다.

        빈 문자열도 그대로 전달한다(경계값 테스트에서 사용).
        """
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    def login_as(self, user: User) -> None:
        """User 데이터 객체로 로그인한다."""
        self.login(user.username, user.password)
