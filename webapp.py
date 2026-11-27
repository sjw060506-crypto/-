"""로컬 전용 웹 앱. python webapp.py 로 실행한다."""
import argparse
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from ledger.files import MAX_BYTES, LedgerError, report_bytes
from main import analyze

ROOT = Path(__file__).resolve().parent
ASSETS = {
    "/": ("web/index.html", "text/html; charset=utf-8"),
    "/style.css": ("web/style.css", "text/css; charset=utf-8"),
    "/app.js": ("web/app.js", "text/javascript; charset=utf-8"),
    "/example.csv": ("examples/finance.csv", "text/csv; charset=utf-8"),
}


class AppHandler(BaseHTTPRequestHandler):
    def reply(self, status, content_type, data):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        asset = ASSETS.get(urlsplit(self.path).path)
        if asset is None:
            self.send_error(404)
            return
        path, mime = asset
        self.reply(200, mime, (ROOT / path).read_bytes())

    def do_POST(self):
        url = urlsplit(self.path)
        if url.path != "/analyze":
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/octet-stream":
            self.send_error(415)
            return
        try:
            size = int(self.headers.get("Content-Length", "-1"))
        except ValueError:
            size = -1
        if not 0 <= size <= MAX_BYTES:
            self.reply(413, "text/plain; charset=utf-8", "2 MiB 이하의 CSV를 선택하세요.".encode())
            return
        category = parse_qs(url.query).get("category", [""])[0]
        try:
            report = analyze(self.rfile.read(size), category)
        except LedgerError as error:
            self.reply(400, "text/plain; charset=utf-8", str(error).encode())
            return
        self.reply(200, "application/json; charset=utf-8", report_bytes(report))


def main():
    parser = argparse.ArgumentParser(description="정산노트 로컬 웹 앱")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), AppHandler)
    except OSError:
        print("서버를 시작할 수 없습니다. --port 8766 등 다른 포트를 지정하세요.", file=sys.stderr)
        return 1
    with server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"{url}  (종료: Ctrl+C)", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
