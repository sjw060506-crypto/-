# 정산노트

행사 지출 CSV를 읽고 분류별 건수·합계·평균과 원본 순서의 지출 내역을 JSON으로 저장하는 Python 프로젝트다. `main.py`가 최종 CLI이며, 브라우저 앱도 같은 분석 함수를 호출한다.

## 실행 환경

Python 3.10 이상과 웹 브라우저가 필요하다. 실행과 CLI 검사는 Python 표준 라이브러리만 사용한다. 검증 환경은 Windows, Python 3.12.14, Chrome 157이다. ZIP을 먼저 풀고 **이 README가 있는 폴더**에서 터미널을 연다. Windows에서 `python` 대신 `py`로 실행해도 된다.

## 웹 앱 사용

Windows에서는 압축을 푼 뒤 `start_app.cmd`를 더블클릭한다. 사용 가능한 Python을 찾아 빈 포트에서 앱을 열며, 이 경우 주소와 포트는 실행 창에 표시된다. 터미널에서 직접 시작할 때는 아래 명령을 쓴다.

```text
python webapp.py
```

자동으로 열린 브라우저에서 다음 순서로 확인한다.

1. **회계팀 예시 불러오기 → 검사 및 정산**을 누른다. 4건, 합계 43,600원, 평균 10,900원이 표시된다.
2. **JSON 저장**을 눌러 내려받은 `report.json`을 연다. `total_won`은 43600이며 목록의 마지막 항목은 `색지, 테이프`다.
3. 분류 필터에 **인쇄비**를 넣고 다시 검사한다. 2건, 18,400원, 평균 9,200원이 표시된다.
4. **파일 선택**으로 `examples/invalid.csv`를 열고 인쇄비 필터를 둔 채 검사한다. 회의비 행의 잘못된 금액을 3행 오류로 안내한다. 이 결과에서는 저장 버튼이 비활성화된다.

브라우저를 따로 열 경우 주소는 `http://127.0.0.1:8765`다. 포트를 이미 사용 중이면 `python webapp.py --port 8766`으로 시작한다. 종료하려면 터미널에서 Ctrl+C를 누른다. 입력은 이 컴퓨터의 로컬 서버에서 처리되고 웹 결과 파일은 브라우저의 다운로드 위치에 저장된다.

## CLI와 세 버전

```text
python -m versions.before examples/club.csv -o v1.json --category 인쇄비
python -m versions.refactored examples/club.csv -o v2.json --category 인쇄비
python main.py examples/club.csv -o v3.json --category 인쇄비
python main.py examples/finance.csv -o report.json --category 인쇄비
```

네 명령 모두 같은 명세의 인쇄비 결과를 만든다. 필터를 생략하면 전체 지출을 정산한다. 기존 JSON을 출력 위치로 지정하면 성공한 실행은 해당 파일을 교체한다. 입력 검증 실패 시 종료 코드는 2이며 기존 결과를 보존한다. 출력 파일의 상위 폴더는 미리 존재해야 한다.

| 단계 | 실행 모듈 | 읽을 수 있는 양식 | 구조 |
| --- | --- | --- | --- |
| V1 기본 | versions.before | 기본 장부 | 열 해석·검증·집계를 한 함수에서 수행 |
| V2 개선 | versions.refactored | 기본 장부 | CsvAdapter, Expense, summarize로 역할 분리 |
| V3 변경 | main | 기본 장부와 회계팀 | 회계팀 열 대응을 추가하여 같은 집계·저장 재사용 |

## 입력과 계산 규칙

- UTF-8 CSV, 최대 2 MiB. UTF-8 BOM을 허용한다. 헤더는 기본 장부의 `항목,분류,금액` 또는 회계팀의 `적요,계정,사용금액`이며 순서는 자유다. 열 누락·중복·추가는 오류다.
- 빈 줄을 건너뛰고 각 셀 양끝의 공백을 제거한다. 항목·분류는 필수다. 금액은 ASCII 숫자 1~9자리(0원 포함)로 쓴다. 항목명 안의 쉼표는 CSV 따옴표로 감싼다.
- 먼저 장부 전체를 검증하고 분류와 정확히 일치하는 행만 합산한다. 중복 항목도 장부에 적힌 독립적인 지출 건으로 취급한다. 첫 오류는 입력 파일의 줄 번호로 안내한다. 헤더 오류·인코딩 오류 등 파일 전체 오류는 종류로 안내한다.
- 평균은 원 단위 반올림이다. 헤더만 있거나 필터와 일치하는 행이 없으면 건수·합계·평균을 0으로 저장한다. 헤더도 없는 파일은 오류다.
- JSON 키는 `filter`(전체이면 null), `count`, `total_won`, `average_won`, `items`다. 각 행에는 `item`, `category`, `amount_won`이 들어간다.

## 검사와 근거

```text
python verify.py
python verify.py --log test-results.json
```

두 명령은 같은 검사를 한다. 두 번째 명령은 현재 실행의 예상값과 실측값도 저장한다. 기존 18개 시나리오와 제출자의 수정 장부 사례 P01을 세 버전에 보내 총 57회 실행한다. 정상 결과의 JSON 전체, UTF-8 바이트, 표준 출력과 종료 코드를 확인한다. 실패 결과의 오류 문구와 이전 파일 바이트 보존 또는 새 파일 미생성을 확인한다. V1·V2의 회계팀 양식 거절도 예상한 동작이다.

| 경로 | 내용 |
| --- | --- |
| `verify.py` | C01~C15 회귀 검사, N01~N03 양식 변경 검사, P01 수정 장부 검사 |
| `evidence/cli-check.json` | 57회 실행의 예상·실측·판정. C02와 P01이 인쇄비 수정 전후에 해당 |
| `evidence/web-check.json` | 실제 브라우저 검사 9건의 예상값·실측값 |
| `evidence/personal-check.json` | P01 별도 기록. 입력 파일별 SHA-256, 기대 결과, 화면 관찰값, 다운로드 JSON, 재검사 시각 |
| `evidence/personal-after.png` | 수정한 장부를 브라우저에서 재검사한 실제 화면 |
| `evidence/app-result.png` | 회계팀 예시를 정산한 실제 브라우저 화면 |
| `evidence/report.json` | 위 화면의 저장 버튼으로 내려받은 JSON |
| `examples/` | 기본 장부, 수정 복사본, 회계팀 장부, 헤더만 있는 장부, 오류 장부 |
| `ledger/files.py`, `ledger/cli.py` | CSV 구문 분석, JSON 직렬화·저장, CLI 공통 진입 처리 |
| `ledger/adapters.py`, `domain.py`, `service.py` (ledger 폴더) | 열 대응, 검증·집계, 호출 순서 |
| `webapp.py`, `web/` | 로컬 HTTP 서버, HTML, CSS, 브라우저 이벤트 처리 |
| `report.html` | 제출자의 검토 문단과 재실행 표를 포함한 5쪽 PDF의 원본 |

## 선택 사항 · 웹 자동 검사 재현

앞의 웹 시연은 브라우저에서 직접 확인할 수 있다. 동일한 9개 자동 검사를 다시 실행하려면 Node.js와 Playwright가 필요하다. 앱을 먼저 열어 놓고 새 터미널에서 다음 명령을 실행한다.

```text
cd checks
npm install
npx playwright install chromium
node web-check.cjs http://127.0.0.1:8765
```

포트는 실제 앱 주소에 맞춘다. 검사 결과·스크린샷·다운로드한 JSON은 `web-test-output/`에 새로 기록한다. 설치된 Chrome으로 검사할 때는 `LEDGER_CHROME` 환경 변수에 실행 파일 경로를 지정할 수 있다. 제공한 실행 기록은 Playwright 1.62.1과 설치된 Chrome으로 만들었다.

## 제출자 검토 사례 P01 재현

제출자는 기본 장부 복사본에서 ‘이름표 출력’ 금액을 6,400원에서 7,400원으로 수정하고 앱 화면을 확인했다. 제출 시 작성한 문단은 `report.html` 5쪽에 있다. 실제로 수정한 CSV는 `examples/club-reviewed.csv`로 수록했다. 아래는 Codex가 두 파일로 다시 실행한 기록이다.

| 입력 · 분류 필터 ‘인쇄비’ | 예상 건수 / 합계 / 평균 | CLI 저장값 | 웹 화면과 다운로드 JSON |
| --- | --- | --- | --- |
| 원본 `club.csv` | 2건 / 18,400원 / 9,200원 | 2건 / 18,400원 / 9,200원 | 2건 / 18,400원 / 9,200원 |
| 수정본 `club-reviewed.csv` | 2건 / 19,400원 / 9,700원 | 2건 / 19,400원 / 9,700원 | 2건 / 19,400원 / 9,700원 |

```text
python main.py examples/club.csv --category 인쇄비 -o before-print.json
python main.py examples/club-reviewed.csv --category 인쇄비 -o after-print.json
```

웹에서 확인하려면 분류 필터에 **인쇄비**를 입력하고 **파일 선택 → 검사 및 정산 → JSON 저장**을 두 파일에 각각 실행한다. `evidence/personal-check.json`의 `expected`는 사전에 정한 기대값이며, `observed`에는 각 입력에 대해 읽은 화면 값과 실제 내려받은 JSON이 들어 있다.

## GitHub 가산점 제출

1. 본인 GitHub 계정에 로그인하고 빈 저장소를 만든다. 저장소 이름 예시는 `club-ledger`다. 수업 정책에 맞는 공개 범위를 고르고, 비공개라면 담당 교수·조교 계정에 읽기 권한을 준다.
2. 저장소의 **uploading an existing file** 또는 **Add file → Upload files**에서 압축을 푼 폴더 안의 소스 파일과 하위 폴더를 올리고 커밋한다. 저장소 첫 화면에서 이 README, `main.py`, `webapp.py`, `examples`, `ledger`, `versions`, `web`, `evidence`를 열 수 있는지 확인한다.
3. 강의 사이트의 **과제2 → 제출 및 평가**에 PDF와 소스 ZIP을 함께 첨부하고, **GitHub 저장소 링크** 칸에 실제 저장소 주소를 넣는다.

## 참고 자료와 AI 사용

강의 11-3 「Adapter와 Facade」 4·12쪽의 인터페이스와 객체 Adapter 설명, 13-1 「AI 평가 방법과 예외 처리 테스트」 12·20쪽의 회귀 검사와 상태 대조를 설계에 참고했다. CSV 구문과 파일 교체는 Python 3.12 공식 문서 [csv.reader](https://docs.python.org/3.12/library/csv.html#csv.reader), [os.replace](https://docs.python.org/3.12/library/os.html#os.replace)를 참고했다. 예시 데이터는 과제용 가상 자료다. 설계·구현·자동 검사·레포트 초안에 OpenAI Codex를 사용했다. 주요 요청과 실제 검토 내용은 레포트 5쪽에 기록했다.
