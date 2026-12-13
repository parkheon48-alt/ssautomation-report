# 협력사 자동화 과제 분석 및 주간보고서 자동 생성

LLM 코딩 지원을 활용한 기말 프로젝트 예제. 가상의 제조 협력사 데이터를 분석하여 실제 인력 절감 효과, 진척률 및 투자 회수기간을 산출한다. 실제 기업 내부 자료는 포함하지 않았다.

## 실행 환경 및 방법
Python 3.10 이상. 인터넷, API 키, 외부 패키지 불필요.

```bash
python -m pip install -r requirements.txt
python app.py --input sample_data.csv --out output --wage 14000000
python -m unittest discover -s tests -v
```
Windows에서는 필요 시 `python` 대신 `py -3` 사용. 생성된 `output/dashboard.html`을 브라우저에서 열고 `weekly_report.md`, `analysis.csv`를 확인한다.

## 입력 데이터
UTF-8 CSV. company(업체), project(과제), investment_vnd(투자비 VND), actual_fte(실제 절감 인력), progress(0~100), status(완료/진행/지연), note(후속 조치). 업체·과제 조합은 고유해야 한다. 완료 상태는 진척률 100과 일치해야 한다. 진행 중인 과제도 이미 실현된 인력 절감만 입력한다.

## 분석 방식
- 월 절감액 = 실제 절감 인력 × 월 인건비(가정값 1,400만 VND).
- 단순 투자 회수기간(개월) = 투자비 / 월 절감액. 절감액 0이면 산정 불가.
- 전체 회수기간 = 전체 투자비 / 전체 월 절감액. 개별 회수기간의 단순 평균이 아니다.
- 완료율 = 완료 건수 / 전체 건수 × 100.
- 유지비, 세금, 할인율, 향후 효과 미반영. 회수기간은 수익률(%)과 다르다.

## 실행 결과
샘플 10개사 10건, 완료 6건(60%), 진행 3건, 지연 1건. 투자비 27.7억 VND, 실제 절감 26 FTE, 월 절감액 3.64억 VND, 회수기간 약 7.6개월. 실제 출력은 `output/`에 포함한다.

## LLM 활용 및 검증
ChatGPT 기반 코드 생성 지원으로 설계, Python 구현, 테스트 및 문서 초안을 작성하였다. Claude Code 또는 Codex CLI를 직접 실행한 것은 아니다. 제출자는 코드를 이해하고 직접 재실행한 뒤 본인의 실제 활용 과정에 맞게 설명을 보완해야 한다.

실제 요청의 요지: 협력사 자동화 과제 ROI 분석 및 주간보고서 자동 생성 시스템을 대신 작성해 달라는 요청.

설계 요구사항을 재구성한 프롬프트 예시(별도 CLI 실행 기록 아님):
1. 가상 CSV로 투자 회수기간, 실제 FTE, 완료율을 계산하는 Python CLI를 작성하라.
2. 절감액 0, 비정상 진척률, 상태 불일치를 처리하고 테스트하라.
3. HTML 대시보드, CSV 분석 결과, Markdown 보고서를 생성하라.

문제 해결 및 검증: 0으로 나누는 오류를 방지하기 위해 절감액이 0이면 None을 반환하도록 설계했다. 진척률 범위와 완료 상태의 일치 여부를 검증한다. 실제 단위 테스트 5개를 실행해 모두 통과했으며 결과는 `output/test_results.txt`에 기록하였다. 발견하지 않은 오류나 수정 이력을 꾸며내지 않았다.

## 파일 구성
- app.py: 분석, 출력 생성, CLI
- sample_data.csv: 가상 데이터
- requirements.txt: 의존성 명세
- tests/test_app.py: 단위 테스트
- output/: 실제 생성 결과
- presentation.pptx / presentation.pdf: 발표 자료

## 확장 계획
기간별 이력 입력, 실제 유지비 반영, Excel 연동, 접근 제어를 갖춘 내부 서비스로 확장 가능하다. 공개 저장소에는 실제 회사 데이터 및 비밀 정보를 올리지 않는다.

실제 생성 HTML 렌더링 이미지: ![대시보드](screenshots/dashboard.png). Chromium 캡처가 시간 초과되어 WeasyPrint로 동일 HTML을 렌더링하였다.
