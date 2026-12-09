# 변경 이력

형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따르고, 버전은 `pyproject.toml`의 값을 그대로 쓴다.

## [미배포] 2026-08-21 기준

CI가 빨간불이던 것을 고치고, 브라우저 없이 도는 테스트 잡을 따로 만들었다. 테스트 대상과 시나리오는 달라지지 않았다.

### 고친 것
- 브라우저가 필요 없는 단위 테스트가 브라우저를 띄우다 실패하던 문제를 고쳤다. 실패 시 스크린샷을 남기는 공용 설정이 모든 테스트에 붙으면서, 화면을 쓰지 않는 테스트까지 브라우저를 켜려 했다. 이제 화면을 쓰는 테스트에서만 켠다.
- GitHub Actions 린트 단계가 실패하던 것. 개발 의존성이 `ruff>=0.6` 식으로 열려 있어 새로 설치할 때마다 최신 ruff가 깔렸고, 새 버전이 import 정렬 검사(I001)를 기본으로 켜면서 기존 코드가 걸렸다. ruff를 `0.15.21`로 고정하고 import 순서를 정리했다. 같은 이유로 playwright, pytest, pytest-playwright, pytest-html도 정확한 버전으로 고정했다.

### 새로 생긴 것
- 브라우저 없이 도는 단위 테스트 20개(가격 파싱, 상품명 변환, 정렬 판정). 로컬에서도 브라우저 설치 없이 확인할 수 있다.
- CI에 `unit` 잡 추가. lint 다음에 브라우저 설치 없이 먼저 돈다.

### 바뀐 것
- 개발용 설치가 정확한 버전만 받는다. 더 새 버전을 쓰려면 `pyproject.toml`을 직접 올려야 한다.
- README를 실행 로그 중심으로 다시 썼다.

### 아직 안 되는 것
- regression 21개는 CI 게이트가 아니다. push마다 도는 건 lint, unit, smoke 4개뿐이고, regression은 로컬이나 수동 실행(`workflow_dispatch`)으로 돌린다.
- CI는 Chromium만 돈다. Firefox와 WebKit은 `--browser` 옵션으로 로컬에서만 돌릴 수 있다.
- 대상 사이트(saucedemo.com)가 응답하지 않거나 마크업을 바꾸면 테스트도 같이 실패한다. API 모킹이나 자체 서버는 없다.
- `pytest-xdist` 없이 순차 실행이다. 케이스가 늘면 실행 시간도 그대로 늘어난다.
- 성능과 접근성은 검증하지 않는다. 기능 플로우만 본다.

## [1.0.0] - 2026-07-15

최초 공개.

### 새로 생긴 것
- 공개 데모 쇼핑몰 SauceDemo 대상 E2E 자동화. Playwright(Python)와 pytest, Page Object Model 구조.
- 로그인, 상품 목록, 장바구니, 체크아웃 시나리오. smoke와 regression 마커로 나눴다.
- 실패 시 스크린샷 저장과 HTML 리포트.
- GitHub Actions CI(lint, smoke).
