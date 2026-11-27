"""내부 지출 형식, 검증 규칙, 필터와 집계."""
import re
from dataclasses import dataclass

from .files import LedgerError


@dataclass(frozen=True)
class Expense:
    item: str
    category: str
    amount_won: int

    @classmethod
    def from_cells(cls, item, category, amount_text, number):
        if not item or not category:
            raise LedgerError(f"{number}행: 항목과 분류를 입력하세요.")
        if not re.fullmatch(r"[0-9]{1,9}", amount_text):
            raise LedgerError(f"{number}행: 금액은 0~999999999 사이의 정수여야 합니다.")
        return cls(item, category, int(amount_text))


def summarize(expenses, category=""):
    category = category.strip()
    selected = [entry for entry in expenses if not category or entry.category == category]
    count = len(selected)
    total = sum(entry.amount_won for entry in selected)
    # 양의 원 단위 평균은 반올림하고, 빈 집합의 평균 표시는 0원으로 정한다.
    average = (total + count // 2) // count if count else 0
    return {
        "filter": category or None,
        "count": count,
        "total_won": total,
        "average_won": average,
        "items": [{"item": e.item, "category": e.category, "amount_won": e.amount_won}
                  for e in selected],
    }
