# qa-e2e-playwright

> E2E test automation portfolio for SauceDemo, built with Playwright (Python), pytest, and the Page Object Model.

[![CI](https://github.com/dheogns1222-sketch/qa-e2e-playwright/actions/workflows/ci.yml/badge.svg)](https://github.com/dheogns1222-sketch/qa-e2e-playwright/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Playwright](https://img.shields.io/badge/playwright-python-2EAD33)](https://playwright.dev/python/)

공개 데모 쇼핑몰 [SauceDemo](https://www.saucedemo.com)를 대상으로 한 **Playwright(Python) 기반 E2E 테스트 자동화** 프로젝트입니다.
로그인 → 상품 탐색 → 장바구니 → 체크아웃 전 구간을 25개 테스트 케이스로 검증하며,
모든 테스트에 **검증 의도와 테스트 설계 기법(동치분할·경계값·상태전이)** 을 docstring으로 명시했습니다.

---

## 왜 만들었나 — 수동 QA의 pain point

2년간 수동 QA로 일하며 매 배포마다 같은 문제를 반복했습니다.

- **회귀 테스트의 병목**: 릴리스마다 같은 시나리오 수십 개를 손으로 다시 밟느라, 정작 새 기능의 탐색적 테스트에 쓸 시간이 부족했습니다.
- **재현 증거의 부재**: "저는 됐는데요"를 넘어서려면 실패 시점의 화면·상태 증거가 필요한데, 수동 테스트는 캡처를 놓치면 끝이었습니다.
- **검증 기준의 휘발**: 케이스 문서와 실제 확인 행위가 분리되어 있어, 문서가 낡으면 무엇을 검증했는지 아무도 몰랐습니다.

이 저장소는 그 세 가지를 코드로 해결하는 연습입니다. **반복 시나리오는 CI가 매 push마다 돌리고**, **실패하면 스크린샷이 자동으로 남고**, **검증 기준은 테스트 코드 자체가 명세**가 됩니다. 수동 QA에서 쌓은 케이스 설계 감각(동치분할·경계값·상태전이)을 그대로 자동화 코드에 옮기는 것이 목표였습니다.

## 아키텍처 — Page Object Model

테스트 코드에는 셀렉터가 등장하지 않습니다. UI 변경 시 Page Object만 수정하면 되도록 관심사를 분리했습니다.

```mermaid
flowchart TB
    subgraph tests["tests/ — 시나리오 (무엇을 검증하나)"]
        TL[test_login.py]
        TI[test_inventory.py]
        TC[test_cart.py]
        TE[test_checkout_e2e.py]
        CF[conftest.py<br/>fixture · 실패 스크린샷]
    end

    subgraph pom["src/saucedemo_e2e/pages/ — Page Object (어떻게 조작하나)"]
        BP[BasePage<br/>공통 헤더·이동]
        LP[LoginPage]
        IP[InventoryPage]
        CP[CartPage]
        KP[CheckoutPage]
        BP --> LP & IP & CP & KP
    end

    subgraph support["지원 계층"]
        DATA["data/users.py<br/>계정·에러 메시지 기대값"]
        UTIL["utils/helpers.py<br/>가격 파싱·정렬 검증"]
    end

    TL --> LP
    TI --> IP
    TC --> IP & CP
    TE --> IP & CP & KP
    CF -.page fixture.-> pom
    pom --> UTIL
    tests --> DATA
    pom ==>|Playwright sync API| SITE[(saucedemo.com)]
```

### 디렉터리 구조

```
qa-e2e-playwright/
├── src/saucedemo_e2e/
│   ├── pages/          # Page Object (base/login/inventory/cart/checkout)
│   ├── data/users.py   # 테스트 계정·배송정보·에러 메시지 기대값
│   └── utils/helpers.py# 가격 파싱, 정렬 불변식 검사 (순수 함수)
├── tests/
│   ├── conftest.py     # 컨텍스트 fixture, 실패 시 스크린샷 자동 저장
│   ├── test_login.py
│   ├── test_inventory.py
│   ├── test_cart.py
│   └── test_checkout_e2e.py
├── .github/workflows/ci.yml
└── pyproject.toml      # 의존성 + pytest + ruff 설정 단일화
```

## 테스트 설계

25개 케이스 전부에 한국어 docstring으로 **검증 의도 + 사용한 설계 기법**을 남겼습니다.

| 설계 기법 | 적용 예 |
|---|---|
| 동치분할 | 로그인 입력 도메인을 유효/잠김/불일치/미등록 4개 클래스로 분할, 정렬 옵션 4종 parametrize |
| 경계값 분석 | 빈 아이디·빈 비밀번호(0자), 장바구니 1→0개, 상품 0개 카트 체크아웃 |
| 상태전이 | 미인증→인증, 배지 0→1→2→1, cart→step-one→step-two→complete 전이와 취소(역방향) |
| 결함 문서화 | 빈 카트 체크아웃이 차단되지 않는 SauceDemo의 알려진 명세 공백을 테스트로 고정 |

## 로컬 실행 가이드

```bash
# 1. 가상환경 생성 (권장)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. 패키지 + 테스트 의존성 설치
pip install -e .

# 3. 브라우저 바이너리 설치 (최초 1회)
playwright install chromium
```

### 실행 명령

| 목적 | 명령 |
|---|---|
| 스모크만 (핵심 플로우, ~1분) | `pytest -m smoke` |
| 회귀 전체 | `pytest -m regression` |
| 전체 스위트 | `pytest` |
| HTML 리포트 생성 | `pytest --html=reports/report.html --self-contained-html` |
| 브라우저 창 띄워서 관찰 | `pytest -m smoke --headed --slowmo 500` |
| 특정 파일만 | `pytest tests/test_checkout_e2e.py` |

### 예시 출력

```text
$ pytest -m smoke --browser chromium
tests/test_login.py::test_login_success_standard_user[chromium] PASSED
tests/test_inventory.py::test_inventory_shows_all_products[chromium] PASSED
tests/test_cart.py::test_added_item_appears_in_cart[chromium] PASSED
tests/test_checkout_e2e.py::test_full_checkout_flow[chromium] PASSED
==================== 4 passed in 21.39s ====================
```

## CI 파이프라인

`.github/workflows/ci.yml` — push/PR마다 자동 실행됩니다.

1. **lint**: `ruff check .` 로 코드 스타일·버그 패턴 검사
2. **smoke**: chromium에서 `-m smoke` 실행
3. **artifact 업로드**: pytest-html 리포트(항상) + 실패 스크린샷(실패 시)

실패한 테스트의 전체 페이지 스크린샷은 `tests/conftest.py`의 hookwrapper가 자동 저장합니다. CI Artifacts 탭에서 내려받아 실패 시점 화면을 바로 확인할 수 있습니다.

## 트러블슈팅 — 대기 전략

### `time.sleep()`을 쓰지 않는 이유

초기에 흔히 하는 실수는 화면 전환을 `sleep(2)`으로 기다리는 것입니다. 이 방식은 두 가지로 망가집니다.

- 네트워크가 느린 날엔 2초로 부족해 **flaky 실패**가 나고,
- 빠른 날엔 매 테스트마다 불필요하게 2초를 낭비해 **스위트가 느려집니다**.

이 프로젝트는 Playwright의 **auto-wait** 에 대기를 전부 위임합니다.

```python
# 나쁜 예 — 고정 대기. 이 저장소에는 sleep이 한 줄도 없다.
time.sleep(2)
assert page.locator(".complete-header").inner_text() == "Thank you for your order!"

# 좋은 예 — expect는 조건이 충족될 때까지 재시도하고, 충족 즉시 통과한다.
expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")
```

- `locator.click()` / `fill()` 은 요소가 attached·visible·enabled·stable 상태가 될 때까지 자동으로 기다린 뒤 동작합니다.
- `expect(...)` 단언은 타임아웃 내에서 폴링하므로, "요소가 아직 안 떴다"는 타이밍 문제와 "정말 안 뜬다"는 결함을 자연스럽게 구분해 줍니다.
- 상태 소멸 검증은 `not_to_be_attached()` 를 사용합니다 — 빈 장바구니에서 배지가 DOM에서 사라지는 것까지 auto-wait로 검증할 수 있습니다.

### 자주 만나는 문제

| 증상 | 원인 · 해결 |
|---|---|
| `Executable doesn't exist` | 브라우저 미설치 — `playwright install chromium` 실행 |
| `Timeout 30000ms exceeded` | 셀렉터 오타이거나 대상 사이트 변경 — `pytest --headed` 로 화면을 직접 확인 |
| 로케일에 따라 실패 | 컨텍스트가 `locale="en-US"` 로 고정되어 있는지 확인 (`conftest.py`) |
| CI에서만 실패 | Artifacts의 실패 스크린샷과 HTML 리포트를 먼저 확인 |

## 기술 스택

- Python 3.10+ / Playwright (sync API) / pytest / pytest-playwright / pytest-html
- ruff (lint) · GitHub Actions (CI) · pyproject.toml 단일 설정

## Author

**Daehun Oh** — 수동 QA 2년, 자동화 전환 중
📧 dheogns1222@gmail.com · GitHub [@dheogns1222-sketch](https://github.com/dheogns1222-sketch)

## License

[MIT](LICENSE) © 2026 Daehun Oh
