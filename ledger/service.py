from .domain import summarize
from .files import LedgerError, csv_rows


def analyze_csv(data, category, adapters):
    rows = csv_rows(data)
    _, header = next(rows, (0, []))
    adapter = next((candidate for candidate in adapters if candidate.accepts(header)), None)
    if adapter is None:
        raise LedgerError("지원하지 않는 CSV 헤더입니다.")
    expenses = [adapter.adapt(header, values, number) for number, values in rows]
    return summarize(expenses, category)
