"""외부 장부의 열을 내부 Expense 형식으로 바꾼다."""
from dataclasses import dataclass

from .domain import Expense
from .files import LedgerError


@dataclass(frozen=True)
class CsvAdapter:
    item_column: str
    category_column: str
    amount_column: str

    def accepts(self, header):
        columns = [self.item_column, self.category_column, self.amount_column]
        return sorted(header) == sorted(columns)

    def adapt(self, header, values, number):
        if len(values) != len(header):
            raise LedgerError(f"{number}행: 열 개수가 헤더와 다릅니다.")
        row = dict(zip(header, values))
        return Expense.from_cells(row[self.item_column], row[self.category_column],
                                  row[self.amount_column], number)


CLUB = CsvAdapter("항목", "분류", "금액")
