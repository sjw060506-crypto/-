"""V2. 역할을 분리하고 기본 장부 Adapter만 등록한 버전."""
from ledger.adapters import CLUB
from ledger.cli import run
from ledger.service import analyze_csv


def analyze(data, category=""):
    return analyze_csv(data, category, (CLUB,))


if __name__ == "__main__":
    raise SystemExit(run(analyze))
