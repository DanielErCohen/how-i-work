#!/usr/bin/env python3
"""Serve a QA run page folder and save the owner's answers.

  python3 serve.py --dir <run page folder> [--bind 127.0.0.1] [--port 8890]

GET /answers.json  -> the saved file (with its "rev"), or {} when there is none
PUT /answers.json  -> JSON object up to 256 KB, written atomically; "rev" goes up by one with each write.
                      If the request carries If-Match: <rev> and that is not the stored rev, nothing is written
                      and the answer is 409 {rev, state}, so two devices never overwrite each other.
Every other PUT, POST, PATCH or DELETE gets 405. Files are served with no-store. Paths outside --dir get 404.
The body must be strict JSON (NaN, Infinity and nesting too deep to read get 400). A request whose Host header is not
localhost, 127.0.0.1, ::1 or the address the server is bound to gets 403, which blocks other web pages that point a
name at this server. Bind to the exact address you open it on. A port already in use ends the run with one line and exit 1.
Binding to anything other than a loopback address is the caller's choice; there is no login.
"""
import argparse, json, os, sys, tempfile, threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

SAVE = "/answers.json"
MAX_BYTES = 256 * 1024
LOCK = threading.Lock()


class Handler(SimpleHTTPRequestHandler):
    timeout = 10

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _json(self, status, body, extra=None):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _path(self):
        return self.path.split("?", 1)[0].split("#", 1)[0]

    def _file(self):
        return os.path.join(self.directory, SAVE.lstrip("/"))

    def _traversal(self):
        # reject encoded or plain ".." segments before the base class resolves anything
        from urllib.parse import unquote
        parts = unquote(self._path()).replace("\\", "/").split("/")
        if ".." in parts:
            self._json(404, {"ok": False, "error": "not found"})
            return True
        return False

    def _stored(self):
        try:
            with open(self._file(), "rb") as f:
                raw = f.read()
            return raw, json.loads(raw)
        except (FileNotFoundError, ValueError, RecursionError):
            return None, None

    def parse_request(self):
        if not super().parse_request():
            return False
        host = (self.headers.get("Host") or "").strip().lower()
        if host:
            name = host[1:host.index("]")] if host.startswith("[") and "]" in host else host.rsplit(":", 1)[0] if host.count(":") == 1 else host
            allowed = {"localhost", "127.0.0.1", "::1", str(self.server.server_address[0]).lower()}
            if name not in allowed:
                self.close_connection = True
                self._json(403, {"ok": False, "error": "host not allowed"})
                return False
        return True

    def do_HEAD(self):
        if not self._traversal():
            super().do_HEAD()

    def do_GET(self):
        if self._traversal():
            return
        if self._path() == SAVE:
            raw, _ = self._stored()
            return self._json(200, raw if raw is not None else {})
        return super().do_GET()

    def do_PUT(self):
        if self._path() != SAVE:
            return self._not_allowed()
        try:
            n = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self.close_connection = True
            return self._json(411, {"ok": False, "error": "Content-Length required"})
        if n < 0 or n > MAX_BYTES:
            self.close_connection = True
            return self._json(413, {"ok": False, "error": "body over 256 KB"})
        raw = self.rfile.read(n)
        if len(raw) < n:
            self.close_connection = True
            return self._json(400, {"ok": False, "error": "body shorter than Content-Length"})
        def no_constant(name):
            raise ValueError(name)
        try:
            obj = json.loads(raw, parse_constant=no_constant)
        except (ValueError, RecursionError):
            return self._json(400, {"ok": False, "error": "not valid JSON"})
        if not isinstance(obj, dict):
            return self._json(400, {"ok": False, "error": "JSON body must be an object"})
        match = (self.headers.get("If-Match") or "").strip().strip('"')
        with LOCK:
            _, stored = self._stored()
            rev = stored.get("rev", 0) if isinstance(stored, dict) else 0
            rev = rev if isinstance(rev, int) else 0
            if match != "" and match != str(rev):
                return self._json(409, {"ok": False, "error": "stale rev", "rev": rev, "state": stored or {}})
            saved = datetime.now(timezone.utc).isoformat(timespec="seconds")
            obj["rev"] = rev + 1
            obj["savedAt"] = saved
            try:
                data = json.dumps(obj, allow_nan=False).encode()
            except (ValueError, RecursionError):
                return self._json(400, {"ok": False, "error": "numbers out of range or nesting too deep"})
            fd, tmp = tempfile.mkstemp(dir=self.directory, prefix=".answers-", suffix=".tmp")
            try:
                with os.fdopen(fd, "wb") as f:
                    f.write(data)
                os.replace(tmp, self._file())
            except OSError as e:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
                return self._json(500, {"ok": False, "error": "could not write: %s" % e.strerror})
        sys.stderr.write("saved answers.json, %d bytes, rev %d, %s\n" % (len(data), rev + 1, saved))
        return self._json(200, {"ok": True, "savedAt": saved, "rev": rev + 1})

    def _not_allowed(self):
        self.close_connection = True
        self._json(405, {"ok": False, "error": "method not allowed"}, {"Allow": "GET, HEAD, PUT"})

    do_POST = do_DELETE = do_PATCH = _not_allowed

    def log_message(self, fmt, *args):
        if self.command not in ("GET", "HEAD"):
            super().log_message(fmt, *args)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dir", required=True, help="the run page folder (holds index.html)")
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8890)
    a = ap.parse_args()
    d = os.path.abspath(a.dir)
    if not os.path.isdir(d):
        sys.exit("not a folder: %s" % d)
    ThreadingHTTPServer.request_queue_size = 64
    try:
        srv = ThreadingHTTPServer((a.bind, a.port), partial(Handler, directory=d))
    except OSError as e:
        sys.exit("serve.py: cannot listen on %s:%d (%s)" % (a.bind, a.port, e.strerror or e))
    print("serving %s on http://%s:%d" % (d, a.bind, a.port), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
