"""V1. 기본 장부의 열 이름, 검증, 집계를 한 함수에서 처리한다."""
import re

from ledger.cli import run
from ledger.files import LedgerError, csv_rows


def analyze(data, category=""):
    rows = csv_rows(data)
    _, header = next(rows, (0, []))
    if sorted(header) != sorted(["항목", "분류", "금액"]):
        raise LedgerError("지원하지 않는 CSV 헤더입니다.")
    category = category.strip()
    items = []
    total = 0
    for number, values in rows:
        if len(values) != 3:
            raise LedgerError(f"{number}행: 열 개수가 헤더와 다릅니다.")
        row = dict(zip(header, values))
        name, group, amount_text = row["항목"], row["분류"], row["금액"]
        if not name or not group:
            raise LedgerError(f"{number}행: 항목과 분류를 입력하세요.")
        if not re.fullmatch(r"[0-9]{1,9}", amount_text):
            raise LedgerError(f"{number}행: 금액은 0~999999999 사이의 정수여야 합니다.")
        amount = int(amount_text)
        if not category or group == category:
            items.append({"item": name, "category": group, "amount_won": amount})
            total += amount
    count = len(items)
    return {"filter": category or None, "count": count, "total_won": total,
            "average_won": (total + count // 2) // count if count else 0, "items": items}


if __name__ == "__main__":
    raise SystemExit(run(analyze))
