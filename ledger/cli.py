import argparse
import sys
from pathlib import Path

from .files import LedgerError, read_input, save_report


def run(analyze):
    parser = argparse.ArgumentParser(description="행사 지출 CSV를 검사하고 정산 JSON을 저장합니다.")
    parser.add_argument("input", type=Path, help="UTF-8 CSV 파일")
    parser.add_argument("-o", "--output", type=Path, required=True, help="저장할 JSON 경로")
    parser.add_argument("--category", default="", help="포함할 분류 (생략하면 전체)")
    args = parser.parse_args()
    try:
        if args.input.resolve() == args.output.resolve():
            raise LedgerError("입력과 출력 파일을 다르게 선택하세요.")
        report = analyze(read_input(args.input), args.category)
        save_report(args.output, report)
    except LedgerError as error:
        print(str(error), file=sys.stderr)
        return 2
    print(f"{report['count']}건 | 합계 {report['total_won']:,}원 | 평균 {report['average_won']:,}원")
    return 0
