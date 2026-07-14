"""순수 함수 헬퍼 — 브라우저 의존성이 없어 단위 검증이 쉽다."""

from __future__ import annotations

import re
from collections.abc import Sequence

_PRICE_PATTERN = re.compile(r"\$?(\d+(?:\.\d+)?)")


def parse_price(text: str) -> float:
    """가격 문자열에서 숫자만 추출한다.

    >>> parse_price("$29.99")
    29.99
    >>> parse_price("Item total: $39.98")
    39.98
    """
    match = _PRICE_PATTERN.search(text)
    if match is None:
        raise ValueError(f"가격을 찾을 수 없습니다: {text!r}")
    return float(match.group(1))


def slugify_product_name(name: str) -> str:
    """상품명을 data-test 속성용 슬러그로 변환한다.

    SauceDemo의 버튼 data-test 규칙:
        'Sauce Labs Backpack' → 'sauce-labs-backpack'
        → data-test='add-to-cart-sauce-labs-backpack'
    """
    return re.sub(r"\s+", "-", name.strip().lower())


def is_sorted(values: Sequence[float] | Sequence[str], *, descending: bool = False) -> bool:
    """시퀀스가 정렬되어 있는지 확인한다 (오름차순 기본).

    >>> is_sorted([1.0, 2.0, 3.0])
    True
    >>> is_sorted(["b", "a"], descending=True)
    True
    """
    # 인접 쌍 비교이므로 길이가 1 차이 나는 것이 의도된 동작 (strict=False)
    if descending:
        return all(a >= b for a, b in zip(values, values[1:], strict=False))
    return all(a <= b for a, b in zip(values, values[1:], strict=False))
