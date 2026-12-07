#!/usr/bin/env python3
"""TikTok downloader (khong logo) - server don gian dung yt-dlp.

Chay:  python server.py
Mo:    http://localhost:8000
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = int(os.environ.get("PORT", "8000"))
HERE = os.path.dirname(os.path.abspath(__file__))
TIKTOK_HOST = re.compile(r"^(www\.|vm\.|vt\.|m\.)?tiktok\.com$", re.I)


def valid_url(u: str) -> bool:
    try:
        p = urlparse(u)
    except Exception:
        return False
    return p.scheme in ("http", "https") and bool(TIKTOK_HOST.match(p.hostname or ""))


def run_ytdlp(args, timeout=90):
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-warnings"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/api/info":
            self.info(q.get("url", [""])[0].strip())
        elif u.path == "/api/download":
            self.download(q.get("url", [""])[0].strip())
        else:
            self._json(404, {"error": "Not found"})

    def info(self, url):
        if not valid_url(url):
            return self._json(400, {"error": "Link không phải link TikTok hợp lệ."})
        try:
            r = run_ytdlp(["-J", "--", url])
        except subprocess.TimeoutExpired:
            return self._json(504, {"error": "Hết thời gian chờ, thử lại sau."})
        if r.returncode != 0:
            return self._json(502, {"error": "Không lấy được video. Kiểm tra lại link hoặc cập nhật yt-dlp."})
        d = json.loads(r.stdout)
        heights = sorted({f.get("height") for f in d.get("formats", [])
                          if f.get("height") and f.get("format_id") != "download"}, reverse=True)
        self._json(200, {
            "title": d.get("title") or "",
            "author": d.get("uploader") or "",
            "thumbnail": d.get("thumbnail") or "",
            "duration": d.get("duration"),
            "best_height": heights[0] if heights else None,
        })

    def download(self, url):
        if not valid_url(url):
            return self._json(400, {"error": "Link không hợp lệ."})
        tmp = tempfile.mkdtemp(prefix="tt_")
        try:
            out = os.path.join(tmp, "video.%(ext)s")
            # Bo ban co watermark (format_id=download), chon do phan giai cao nhat <= 1080
            r = run_ytdlp(["-f", "b[format_id!=download]/b[format_id!*=download]",
                           "-S", "res:1080,br", "-o", out, "--", url], timeout=180)
            files = os.listdir(tmp)
            if r.returncode != 0 or not files:
                return self._json(502, {"error": "Tải video thất bại."})
            path = os.path.join(tmp, files[0])
            size = os.path.getsize(path)
            self.send_response(200)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Content-Length", str(size))
            self.send_header("Content-Disposition", 'attachment; filename="tiktok-video.mp4"')
            self.end_headers()
            with open(path, "rb") as f:
                shutil.copyfileobj(f, self.wfile)
        except subprocess.TimeoutExpired:
            self._json(504, {"error": "Hết thời gian chờ."})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        lan = s.getsockname()[0]
        s.close()
    except Exception:
        lan = "IP-may-tinh"
    print(f"Trên máy tính: http://localhost:{PORT}")
    print(f"Trên điện thoại (cùng Wi-Fi): http://{lan}:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
