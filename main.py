"""V3. 회계팀 양식도 읽는 최종 버전. CLI와 웹 앱이 analyze를 공유한다."""
from ledger.adapters import CLUB, CsvAdapter
from ledger.cli import run
from ledger.service import analyze_csv

FINANCE = CsvAdapter("적요", "계정", "사용금액")
FORMATS = (CLUB, FINANCE)


def analyze(data, category=""):
    return analyze_csv(data, category, FORMATS)


if __name__ == "__main__":
    raise SystemExit(run(analyze))
