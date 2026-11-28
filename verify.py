"""세 버전을 독립된 CLI 프로세스로 실행하고 결과와 실제 파일 내용을 대조한다."""
import argparse
import json
import os
import platform
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
VERSIONS = {"V1": "versions.before", "V2": "versions.refactored", "V3": "main"}
SENTINEL = b'{"previous":true}\n'
HEADER_ERROR = "지원하지 않는 CSV 헤더입니다."
AMOUNT_ERROR = "3행: 금액은 0~999999999 사이의 정수여야 합니다."


def result(count, total, average, rows, category=None):
    return {"filter": category, "count": count, "total_won": total, "average_won": average,
            "items": [{"item": name, "category": group, "amount_won": amount}
                      for name, group, amount in rows]}


ROWS = [("포스터 인쇄", "인쇄비", 12000), ("이름표 출력", "인쇄비", 6400),
        ("운영 회의 다과", "회의비", 9600), ("색지, 테이프", "재료비", 15600)]
ALL = result(4, 43600, 10900, ROWS)
PRINT = result(2, 18400, 9200, ROWS[:2], "인쇄비")


@dataclass
class Case:
    code: str
    title: str
    data: bytes | None
    category: str
    expected: dict | str
    fresh: bool = False
    new_format: bool = False
    same_path: bool = False


def cases():
    club = (EXAMPLES / "club.csv").read_bytes()
    finance = (EXAMPLES / "finance.csv").read_bytes()
    return [
        Case("C01", "기본 장부 전체", club, "", ALL),
        Case("C02", "분류 공백 제거와 일치 필터", club, " 인쇄비 ", PRINT),
        Case("C03", "헤더만 있는 장부", (EXAMPLES / "empty.csv").read_bytes(), "", result(0, 0, 0, [])),
        Case("C04", "일치 분류 없음", club, "배송비", result(0, 0, 0, [], "배송비")),
        Case("C05", "필터 밖 음수와 이전 결과 보존", (EXAMPLES / "invalid.csv").read_bytes(), "인쇄비", AMOUNT_ERROR),
        Case("C06", "중복 헤더와 새 출력 경로", "항목,분류,분류\n".encode(), "", HEADER_ERROR, fresh=True),
        Case("C07", "잘못된 인코딩", b"\xff\xfe\x31", "", "UTF-8로 저장한 CSV가 필요합니다."),
        Case("C08", "0원 포함 평균 0.5원 반올림", "금액,항목,분류\n0,기부 종이,재료비\n1,봉투,재료비".encode("utf-8-sig"),
             "", result(2, 1, 1, [("기부 종이", "재료비", 0), ("봉투", "재료비", 1)])),
        Case("C09", "파일 없음", None, "", "입력 파일이 없습니다."),
        Case("C10", "행의 열 수 부족", "항목,분류,금액\n이름표,인쇄비".encode(), "", "2행: 열 개수가 헤더와 다릅니다."),
        Case("C11", "입력 경로에 저장 시도", club, "", "입력과 출력 파일을 다르게 선택하세요.", same_path=True),
        Case("C12", "파일 크기 상한 초과", b"x" * (2 * 1024 * 1024 + 1), "", "2 MiB 이하의 CSV를 선택하세요."),
        Case("C13", "빈 항목명", "항목,분류,금액\n  ,인쇄비,5000".encode(), "", "2행: 항목과 분류를 입력하세요."),
        Case("C14", "닫히지 않은 따옴표", '항목,분류,금액\n"인쇄,인쇄비,500'.encode(), "", "2행: CSV 문법을 확인하세요."),
        Case("C15", "빈 파일", b"", "", HEADER_ERROR),
        Case("N01", "회계팀 양식 전체", finance, "", ALL, new_format=True),
        Case("N02", "회계팀 양식 필터", finance, "인쇄비", PRINT, new_format=True),
        Case("N03", "회계팀 양식의 잘못된 금액", "사용금액,적요,계정\n12000,포스터 인쇄,인쇄비\n-100,다과,회의비".encode(),
             "인쇄비", AMOUNT_ERROR, new_format=True),
        Case("P01", "제출자가 수정한 장부의 인쇄비 재정산",
             (EXAMPLES / "club-reviewed.csv").read_bytes(), "인쇄비",
             result(2, 19400, 9700,
                    [("포스터 인쇄", "인쇄비", 12000), ("이름표 출력", "인쇄비", 7400)], "인쇄비")),
    ]


def run_case(case, version, module, folder):
    folder.mkdir()
    source, target = folder / "input.csv", folder / "report.json"
    if case.data is not None:
        source.write_bytes(case.data)
    if case.same_path:
        target = source
    elif not case.fresh:
        target.write_bytes(SENTINEL)
    before = target.read_bytes() if target.exists() else None
    expectation = HEADER_ERROR if case.new_format and version != "V3" else case.expected
    command = [sys.executable, "-X", "utf8", "-m", module, str(source), "-o", str(target),
               "--category", case.category]
    proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=20)
    after = target.read_bytes() if target.exists() else None
    stdout, stderr = proc.stdout.rstrip("\r\n"), proc.stderr.rstrip("\r\n")
    if isinstance(expectation, str):
        expected = {"exit": 2, "stdout": "", "stderr": expectation,
                    "file": "absent" if before is None else "preserved"}
        state = "absent" if after is None else "preserved" if after == before else "changed"
        actual = {"exit": proc.returncode, "stdout": stdout, "stderr": stderr, "file": state}
    else:
        summary = f"{expectation['count']}건 | 합계 {expectation['total_won']:,}원 | 평균 {expectation['average_won']:,}원"
        expected = {"exit": 0, "stdout": summary, "stderr": "", "json": expectation, "exact_utf8": True}
        wanted = (json.dumps(expectation, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        actual = {"exit": proc.returncode, "stdout": stdout, "stderr": stderr,
                  "json": json.loads(after) if after else None, "exact_utf8": wanted == after}
    return {"case": case.code, "title": case.title, "version": version,
            "expected": expected, "actual": actual, "pass": actual == expected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, help="기대값과 실측값을 기록할 JSON 경로")
    args = parser.parse_args()
    records = []
    with TemporaryDirectory() as temp:
        for case in cases():
            results = []
            for version, module in VERSIONS.items():
                rec = run_case(case, version, module, Path(temp) / (case.code + version))
                records.append(rec)
                results.append(version + (" OK" if rec["pass"] else " FAIL"))
                if not rec["pass"]:
                    print(json.dumps(rec, ensure_ascii=False, indent=2))
            print(case.code, case.title, "|", " / ".join(results))
    passed = sum(rec["pass"] for rec in records)
    print(f"{passed}/{len(records)} 통과")
    if args.log:
        data = {"time_kst": datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="seconds"),
                "python": platform.python_version(), "system": platform.system(),
                "passed": passed, "runs": len(records), "records": records}
        args.log.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if passed == len(records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
