"""로그인 기능 테스트.

입력 도메인을 동치분할로 나누고, 각 클래스의 대표값과 경계값(빈 입력)을 검증한다.

| 클래스              | 대표값                          | 기대 결과            |
|---------------------|---------------------------------|----------------------|
| 유효 계정           | standard_user / secret_sauce    | 인벤토리 진입        |
| 잠긴 계정           | locked_out_user                 | 잠김 에러            |
| 비밀번호 불일치     | standard_user / wrong_password  | 자격증명 에러        |
| 미등록 계정         | no_such_user_42                 | 자격증명 에러        |
| 빈 아이디(경계값)   | "" / secret_sauce               | Username required    |
| 빈 비밀번호(경계값) | standard_user / ""              | Password required    |
"""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from saucedemo_e2e.data.users import (
    ERROR_BAD_CREDENTIALS,
    ERROR_LOCKED_OUT,
    ERROR_PASSWORD_REQUIRED,
    ERROR_USERNAME_REQUIRED,
    INVALID_PASSWORD_USER,
    LOCKED_OUT_USER,
    NONEXISTENT_USER,
    STANDARD_USER,
    VALID_PASSWORD,
)
from saucedemo_e2e.pages import LoginPage


@pytest.mark.smoke
def test_login_success_standard_user(login_page: LoginPage) -> None:
    """검증 의도: 유효 계정으로 로그인하면 인벤토리 화면으로 전이된다.

    설계 기법: 동치분할(유효 클래스 대표값) + 상태전이(미인증 → 인증).
    로그인은 모든 시나리오의 진입점이므로 smoke로 지정.
    """
    login_page.open()
    login_page.login_as(STANDARD_USER)

    expect(login_page.page).to_have_url(f"{login_page.base_url}/inventory.html")


@pytest.mark.regression
def test_login_wrong_password_shows_error(login_page: LoginPage) -> None:
    """검증 의도: 비밀번호 불일치 시 로그인이 거부되고 명확한 에러가 노출된다.

    설계 기법: 동치분할(무효 클래스 — 비밀번호 불일치 대표값).
    에러 '문구'까지 고정 검증해 사용자 안내 메시지 회귀도 감지한다.
    """
    login_page.open()
    login_page.login_as(INVALID_PASSWORD_USER)

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_contain_text(ERROR_BAD_CREDENTIALS)
    # 실패 시 URL이 이동하지 않아야 한다 (상태 유지 확인)
    expect(login_page.page).not_to_have_url(f"{login_page.base_url}/inventory.html")


@pytest.mark.regression
def test_login_locked_out_user_is_blocked(login_page: LoginPage) -> None:
    """검증 의도: 잠금 처리된 계정은 올바른 비밀번호로도 로그인할 수 없다.

    설계 기법: 상태전이 — '잠김' 상태의 계정은 (자격증명 유효 여부와 무관하게)
    인증 상태로 전이될 수 없어야 한다. 비밀번호가 맞는데도 거부되는지가 핵심.
    """
    login_page.open()
    login_page.login_as(LOCKED_OUT_USER)

    expect(login_page.error_message).to_contain_text(ERROR_LOCKED_OUT)
    expect(login_page.page).not_to_have_url(f"{login_page.base_url}/inventory.html")


@pytest.mark.regression
def test_login_nonexistent_user_shows_error(login_page: LoginPage) -> None:
    """검증 의도: 미등록 계정 로그인 시도는 자격증명 에러로 거부된다.

    설계 기법: 동치분할(무효 클래스 — 미등록 사용자 대표값).
    '비밀번호 불일치'와 동일한 에러를 반환하는지 확인 —
    계정 존재 여부를 노출하지 않는 것은 보안 관점에서도 올바른 동작이다.
    """
    login_page.open()
    login_page.login_as(NONEXISTENT_USER)

    expect(login_page.error_message).to_contain_text(ERROR_BAD_CREDENTIALS)


@pytest.mark.regression
def test_login_empty_username_shows_required_error(login_page: LoginPage) -> None:
    """검증 의도: 아이디가 비어 있으면 필수 입력 에러가 노출된다.

    설계 기법: 경계값 분석 — 입력 길이의 최소 경계(0자, 빈 문자열).
    """
    login_page.open()
    login_page.login("", VALID_PASSWORD)

    expect(login_page.error_message).to_contain_text(ERROR_USERNAME_REQUIRED)


@pytest.mark.regression
def test_login_empty_password_shows_required_error(login_page: LoginPage) -> None:
    """검증 의도: 비밀번호가 비어 있으면 필수 입력 에러가 노출된다.

    설계 기법: 경계값 분석 — 입력 길이의 최소 경계(0자, 빈 문자열).
    아이디는 유효값으로 고정해 비밀번호 필드만 격리 검증한다.
    """
    login_page.open()
    login_page.login(STANDARD_USER.username, "")

    expect(login_page.error_message).to_contain_text(ERROR_PASSWORD_REQUIRED)
