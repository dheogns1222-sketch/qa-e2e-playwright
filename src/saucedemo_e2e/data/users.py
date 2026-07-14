"""테스트 계정 데이터.

SauceDemo가 공식 제공하는 데모 계정이며 실제 자격증명이 아니다.
테스트 데이터와 테스트 로직을 분리해, 계정 변경 시 이 파일만 수정하면 된다.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """로그인 계정 한 벌. frozen=True로 테스트 중 변조를 막는다."""

    username: str
    password: str
    description: str = ""


#: SauceDemo 공통 비밀번호 (사이트가 로그인 화면에 공개하는 데모 값)
VALID_PASSWORD = "secret_sauce"

#: 정상 사용자 — 모든 기능이 정상 동작하는 기준 계정
STANDARD_USER = User("standard_user", VALID_PASSWORD, "정상 사용자")

#: 잠긴 사용자 — 로그인 시도 시 잠김 에러가 발생해야 하는 계정
LOCKED_OUT_USER = User("locked_out_user", VALID_PASSWORD, "잠금 처리된 사용자")

#: UI 결함이 심어진 사용자 (탐색적 테스트용, 본 스위트에서는 미사용)
PROBLEM_USER = User("problem_user", VALID_PASSWORD, "UI 결함 사용자")

#: 잘못된 비밀번호 조합 — 동치분할의 '무효 클래스' 대표값
INVALID_PASSWORD_USER = User("standard_user", "wrong_password", "비밀번호 불일치")

#: 존재하지 않는 계정 — 동치분할의 '무효 클래스' 대표값
NONEXISTENT_USER = User("no_such_user_42", VALID_PASSWORD, "미등록 사용자")


@dataclass(frozen=True)
class ShippingInfo:
    """체크아웃 Step One 배송 정보."""

    first_name: str
    last_name: str
    postal_code: str


#: 정상 배송 정보
VALID_SHIPPING = ShippingInfo("Daehun", "Oh", "04524")

# ---------------------------------------------------------------------------
# 에러 메시지 기대값 (명세 역할 — 문구 변경도 회귀로 감지)
# ---------------------------------------------------------------------------
ERROR_LOCKED_OUT = "Epic sadface: Sorry, this user has been locked out."
ERROR_BAD_CREDENTIALS = (
    "Epic sadface: Username and password do not match any user in this service"
)
ERROR_USERNAME_REQUIRED = "Epic sadface: Username is required"
ERROR_PASSWORD_REQUIRED = "Epic sadface: Password is required"
ERROR_FIRST_NAME_REQUIRED = "Error: First Name is required"
ERROR_LAST_NAME_REQUIRED = "Error: Last Name is required"
ERROR_POSTAL_CODE_REQUIRED = "Error: Postal Code is required"
