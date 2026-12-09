"""utils/helpers.py 단위 테스트 — 브라우저 없이 도는 순수 함수 검증.

기존 스위트는 전부 실브라우저(Playwright) E2E라 CI에서 무겁고,
parse_price/slugify_product_name은 실제로 어디서도 직접 단위 테스트된 적이
없었다(inventory/checkout 페이지 객체를 통해 간접 실행만 됨).
여기서는 브라우저 기동 없이 그 로직만 떼어 경계값·동치분할로 검증한다.
"""

from __future__ import annotations

import pytest

from saucedemo_e2e.utils.helpers import is_sorted, parse_price, slugify_product_name


# ---------------------------------------------------------------------------
# parse_price
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("$29.99", 29.99),  # 정상 클래스: 기본 가격 표기
        ("Item total: $39.98", 39.98),  # 정상 클래스: 라벨이 붙은 합계 텍스트
        ("$0.00", 0.0),  # 경계값: 최소 가격 0
        ("$1234.56", 1234.56),  # 동치분할: 정수부 자릿수가 큰 값
        ("29.99", 29.99),  # 동치분할: $ 기호 없이도 파싱돼야 함
    ],
)
def test_parse_price_extracts_numeric_value(text: str, expected: float) -> None:
    """동치분할(유효 클래스): $ 유무·자릿수와 무관하게 숫자만 정확히 뽑아야 한다."""
    assert parse_price(text) == expected


def test_parse_price_raises_on_text_without_number() -> None:
    """오류 처리 경로(동치분할 무효 클래스): 숫자가 없는 문자열은 ValueError로 실패해야 한다.

    회귀 방지: 페이지 구조가 바뀌어 엉뚱한 텍스트(예: 빈 셀렉터 결과)가 들어와도
    조용히 0.0 등을 반환하며 넘어가면 안 되고, 명확히 실패해야 실제 버그를 놓치지 않는다.
    """
    with pytest.raises(ValueError, match="가격을 찾을 수 없습니다"):
        parse_price("Out of stock")


def test_parse_price_raises_on_empty_string() -> None:
    """경계값(빈 입력): 빈 문자열도 숫자 없음과 동일하게 ValueError여야 한다."""
    with pytest.raises(ValueError):
        parse_price("")


# ---------------------------------------------------------------------------
# slugify_product_name
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Sauce Labs Backpack", "sauce-labs-backpack"),  # 정상 클래스: 2단어 이상
        ("Sauce Labs Onesie", "sauce-labs-onesie"),
        ("Test.allTheThings() T-Shirt (Red)", "test.allthethings()-t-shirt-(red)"),  # 특수문자 보존
        ("Backpack", "backpack"),  # 경계값: 공백 없는 한 단어
        ("  Padded   Name  ", "padded-name"),  # 경계값: 앞뒤/연속 공백
    ],
)
def test_slugify_product_name_matches_data_test_convention(name: str, expected: str) -> None:
    """동치분할: SauceDemo의 data-test 속성 규칙(소문자+하이픈)을 그대로 재현해야 한다.

    이 슬러그가 실제 버튼 셀렉터(add-to-cart-<slug>)에 쓰이므로, 여기서 어긋나면
    브라우저 테스트에서 '요소를 찾을 수 없음'으로만 보이는 원인 불명 실패가 난다.
    """
    assert slugify_product_name(name) == expected


def test_slugify_product_name_is_idempotent_on_already_slugged_input() -> None:
    """회귀 방지: 이미 슬러그 형태인 입력을 다시 넣어도 같은 값을 유지해야 한다."""
    slug = "sauce-labs-backpack"
    assert slugify_product_name(slug) == slug


# ---------------------------------------------------------------------------
# is_sorted
# ---------------------------------------------------------------------------
def test_is_sorted_ascending_true_for_sorted_floats() -> None:
    """정상 클래스: 오름차순으로 정렬된 숫자 목록은 True."""
    assert is_sorted([7.99, 9.99, 15.99, 49.99]) is True


def test_is_sorted_ascending_false_when_out_of_order() -> None:
    """무효 클래스(회귀 방지): 정렬 검증 함수가 항상 True를 반환하는 버그를 잡기 위해
    실제로 순서가 어긋난 입력에서는 False가 나와야 한다."""
    assert is_sorted([49.99, 7.99, 15.99]) is False


def test_is_sorted_descending_flag_reverses_comparison() -> None:
    """정상 클래스: descending=True는 내림차순 정렬 여부를 검사해야 한다."""
    assert is_sorted(["z", "m", "a"], descending=True) is True
    assert is_sorted(["z", "m", "a"], descending=False) is False


@pytest.mark.parametrize("values", [[], [1.0], ["only-one"]])
def test_is_sorted_boundary_empty_and_single_element_are_trivially_sorted(values) -> None:
    """경계값 분석: 빈 목록과 원소 1개짜리 목록은 비교할 짝이 없으므로 항상 True여야 한다."""
    assert is_sorted(values) is True


def test_is_sorted_handles_duplicate_adjacent_values() -> None:
    """경계값: 동일 가격이 연속(예: 동가 상품)이어도 '오름차순 위반'으로 오판하면 안 된다."""
    assert is_sorted([9.99, 9.99, 15.99]) is True
