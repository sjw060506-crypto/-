"""모든 버전이 사용하는 파일 읽기, CSV 구문 분석, JSON 기록."""
import csv
import io
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

MAX_BYTES = 2 * 1024 * 1024


class LedgerError(ValueError):
    """사용자가 입력이나 저장 위치를 수정해 해결할 수 있는 오류."""


def read_input(path):
    try:
        with Path(path).open("rb") as source:
            return source.read(MAX_BYTES + 1)
    except FileNotFoundError as error:
        raise LedgerError("입력 파일이 없습니다.") from error
    except OSError as error:
        raise LedgerError("입력 파일을 열 수 없습니다.") from error


def csv_rows(data):
    if len(data) > MAX_BYTES:
        raise LedgerError("2 MiB 이하의 CSV를 선택하세요.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise LedgerError("UTF-8로 저장한 CSV가 필요합니다.") from error
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        for row in reader:
            if row:
                yield reader.line_num, [cell.strip() for cell in row]
    except csv.Error as error:
        raise LedgerError(f"{reader.line_num}행: CSV 문법을 확인하세요.") from error


def report_bytes(report):
    return (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def save_report(path, report):
    """완성된 JSON만 교체한다. 쓰기에 실패하면 이전 보고서를 보존한다."""
    target = Path(path)
    temporary = None
    try:
        with NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(report_bytes(report))
        os.replace(temporary, target)
    except OSError as error:
        raise LedgerError("저장 위치와 쓰기 권한을 확인하세요.") from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
