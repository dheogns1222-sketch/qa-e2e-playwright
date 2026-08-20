# qa-e2e-playwright

수동 QA 2년 동안 릴리스마다 손으로 반복하던 회귀 테스트를 자동화한 저장소다. 대상은 공개 데모 쇼핑몰 [SauceDemo](https://www.saucedemo.com), 도구는 Playwright(Python) + pytest, 구조는 Page Object Model이다.

[![CI](https://github.com/dheogns1222-sketch/qa-e2e-playwright/actions/workflows/ci.yml/badge.svg)](https://github.com/dheogns1222-sketch/qa-e2e-playwright/actions/workflows/ci.yml)

## 실행 로그

로그인, 상품 정렬, 장바구니, 체크아웃 3단계를 전부 실브라우저(Chromium)로 실행한 결과다. 아래는 지어낸 출력이 아니라 이 저장소 루트에서 직접 돌린 커맨드와 그대로 캡처한 터미널 출력이다.

```text
$ python -m pytest --browser chromium -v
collecting ... collected 45 items

tests/test_cart.py::test_added_item_appears_in_cart[chromium] PASSED
tests/test_cart.py::test_multiple_items_all_listed[chromium] PASSED
tests/test_cart.py::test_remove_item_from_cart_page[chromium] PASSED
tests/test_cart.py::test_remove_last_item_empties_cart[chromium] PASSED
tests/test_cart.py::test_cart_persists_across_navigation[chromium] PASSED
tests/test_checkout_e2e.py::test_full_checkout_flow[chromium] PASSED
tests/test_checkout_e2e.py::test_order_summary_total_is_consistent[chromium] PASSED
tests/test_checkout_e2e.py::test_checkout_requires_all_shipping_fields[chromium-empty-first-name] PASSED
tests/test_checkout_e2e.py::test_cancel_returns_to_cart_with_items_kept[chromium] PASSED
tests/test_checkout_e2e.py::test_empty_cart_checkout_is_not_blocked_known_gap[chromium] PASSED
...
tests/test_login.py::test_login_empty_password_shows_required_error[chromium] PASSED
tests/test_inventory.py::test_sort_orders_products_correctly[chromium-price-high-to-low] PASSED

============================= 45 passed in 14.71s ==============================
```

45개 중 4개는 `smoke`, 21개는 `regression`, 나머지 20개는 브라우저 없이 도는 순수 함수 단위 테스트다(`test_helpers.py`). 마커별로 따로 실행한 결과도 실제로 남긴다.

```text
$ python -m pytest -m smoke --browser chromium
collected 45 items / 41 deselected / 4 selected
====================== 4 passed, 41 deselected in 2.53s =======================

$ python -m pytest tests/test_helpers.py -v
collected 20 items
============================= 20 passed in 1.81s ==============================

$ ruff check .
All checks passed!
```

CI에서는 `lint → unit → smoke` 순으로 이 세 명령이 그대로 돈다(`.github/workflows/ci.yml`).

## 무엇을 검증하나 — Page Object Model

테스트 파일에는 CSS 셀렉터가 한 줄도 없다. 로그인 폼, 상품 목록, 장바구니, 체크아웃 3단계를 각각 `LoginPage` / `InventoryPage` / `CartPage` / `CheckoutPage` 객체로 감싸고, 공통 헤더(장바구니 아이콘·배지)만 `BasePage`에 둔다.

```
src/saucedemo_e2e/
├── pages/       BasePage, LoginPage, InventoryPage, CartPage, CheckoutPage
├── data/        테스트 계정, 배송정보, 에러 메시지 기대값
└── utils/       parse_price, slugify_product_name, is_sorted (순수 함수)
tests/
├── conftest.py  page/context 픽스처, 실패 시 스크린샷 자동 저장
├── test_login.py / test_inventory.py / test_cart.py / test_checkout_e2e.py
└── test_helpers.py   브라우저 없이 도는 유틸 단위 테스트
```

Page Object로 나눈 이유는 하나다. SauceDemo의 버튼 하나가 `data-test` 속성을 바꾸면, 셀렉터가 테스트 코드 곳곳에 흩어져 있을 때는 실패한 테스트 25개를 다 열어봐야 원인을 찾는다. Page Object로 모으면 고칠 곳이 한 파일로 줄어든다. `utils/helpers.py`의 `parse_price` 같은 함수를 페이지 객체 밖으로 뺀 것도 같은 이유다. 브라우저 없이 `test_helpers.py`만으로 20개 케이스를 1.81초에 검증할 수 있어, CI의 `unit` 잡은 브라우저 설치 없이 먼저 돈다.

## smoke / regression을 나눈 이유

`smoke`는 로그인 성공, 상품 목록 조회, 장바구니 담기, 체크아웃 완료까지 4개뿐이다. 이 4개가 깨지면 나머지는 볼 필요도 없는 핵심 플로우라서 push마다 돈다. `regression`은 잠긴 계정, 빈 아이디, 정렬 4종, 배송 정보 누락 같은 경계값·부정 케이스 21개를 담는다. push마다 21개를 다 돌리면 CI가 느려지고, 매번 도는 테스트가 늘수록 어느 실패가 진짜 회귀인지 찾는 시간도 늘어난다. 그래서 smoke만 CI 게이트로 걸고 regression은 필요할 때 수동으로 돌린다.

## 로컬 실행

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
playwright install chromium      # 최초 1회
```

| 목적 | 명령 |
|---|---|
| 스모크만 | `pytest -m smoke` |
| 회귀 전체 | `pytest -m regression` |
| 브라우저 없는 단위 테스트만 | `pytest tests/test_helpers.py` |
| 전체 스위트 | `pytest` |
| 브라우저 창 띄워서 관찰 | `pytest -m smoke --headed --slowmo 500` |
| HTML 리포트 생성 | `pytest --html=reports/report.html --self-contained-html` |

## sleep을 쓰지 않는 이유

화면 전환을 `time.sleep(2)`로 기다리면 두 가지로 망가진다. 네트워크가 느린 날엔 2초로 부족해 flaky하게 실패하고, 빠른 날엔 매번 2초씩 낭비해 스위트가 느려진다.

```python
# 이 저장소에는 없는 코드
time.sleep(2)
assert page.locator(".complete-header").inner_text() == "Thank you for your order!"

# 실제로 쓰는 방식 — 조건이 충족될 때까지 폴링하고, 충족 즉시 통과한다
expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")
```

`locator.click()` / `fill()`은 요소가 attached, visible, enabled, stable 상태가 될 때까지 자동으로 기다린 뒤 동작한다. `expect()` 단언도 타임아웃 안에서 재시도하므로, "아직 안 떴다"는 타이밍 문제와 "정말 안 뜬다"는 결함을 구분해 준다. 빈 장바구니에서 배지가 DOM에서 완전히 사라지는 것까지 확인할 때는 `not_to_be_attached()`를 쓴다.

## 이 저장소가 안 하는 것

- regression 21개는 CI 게이트가 아니다. `ci.yml`은 lint, unit(`test_helpers.py`), smoke(4개)만 push마다 돌린다. regression은 로컬이나 `workflow_dispatch`로 수동 실행해야 한다.
- CI는 Chromium 한 종류만 돈다. Firefox, WebKit은 `--browser` 옵션으로 로컬에서 돌릴 수는 있지만 크로스 브라우저 검증이 CI에 걸려 있지는 않다.
- `saucedemo.com`이 응답하지 않거나 마크업을 바꾸면 이 테스트도 같이 실패한다. API 모킹이나 자체 서버는 없다.
- `pytest-xdist` 없이 순차 실행이다. 케이스가 늘면 스위트 시간도 그대로 늘어난다.
- 성능, 접근성 검증은 다루지 않는다. 기능 플로우가 맞는지만 본다.

## 기술 스택

Python 3.10 · Playwright(sync API) 1.61 · pytest 9.1 · pytest-playwright 0.8 · pytest-html 4.2 · ruff 0.15 · GitHub Actions

## Author

**Daehun Oh** — 수동 QA 2년, 자동화 전환 중. GitHub [@dheogns1222-sketch](https://github.com/dheogns1222-sketch)

## License

[MIT](LICENSE) © 2026 Daehun Oh
