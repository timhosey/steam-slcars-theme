#!/usr/bin/env python3
"""
SLCARS — dump Steam's real class names, without opening a browser.

Steam's UI is a Chromium app exposing the Chrome DevTools Protocol —
the same thing chrome://inspect talks to. This talks to it directly,
runs dump-classes.js in each Steam UI tab, and writes the results out.

PORTS. Steam's debugger binds 127.0.0.1:8080. Port 8081, which the
DeckThemes docs tell you to use, is a socat forward
(steam-web-debug-portforward@.service) that re-exposes 8080 on 0.0.0.0
so OTHER machines can reach it. SteamOS sets that up; Bazzite and most
other distros often don't, which is why 8081 refuses connections there.
On the machine Steam is running on you want 8080. This probes both.

No Chrome, no DevTools, no alt-tabbing out of Big Picture. Pure standard
library, so nothing to install on an immutable distro.

    # on the Bazzite box, with Steam running
    python3 SLCARS/tools/cef-dump.py

    python3 SLCARS/tools/cef-dump.py --list        # just show the tabs
    python3 SLCARS/tools/cef-dump.py --tab Quick   # one tab by name
    python3 SLCARS/tools/cef-dump.py --host 192.168.1.42   # from elsewhere

Writes slcars-dump.txt next to wherever you ran it.
"""

import argparse
import base64
import json
import os
import re
import socket
import struct
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "dump-classes.js")

# Tabs worth dumping, in the order we care about them.
WANTED = ("Steam Big Picture Mode", "QuickAccess", "MainMenu", "SP")

# 8080 is Steam's own bind; 8081 the socat forward; the rest are long shots.
PORTS = (8080, 8081, 8082, 9222)


# ── a minimal WebSocket client ──────────────────────────────────────
# CDP speaks WebSocket. The protocol is small enough to implement here
# rather than depend on a package that won't be installed.
class WS:
    def __init__(self, url, timeout=20.0):
        m = re.match(r"ws://([^:/]+):(\d+)(/.*)$", url)
        if not m:
            raise ValueError("unrecognised ws url: %s" % url)
        host, port, path = m.group(1), int(m.group(2)), m.group(3)

        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)

        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            "GET %s HTTP/1.1\r\n"
            "Host: %s:%d\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            "Sec-WebSocket-Key: %s\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "\r\n" % (path, host, port, key)
        )
        self.sock.sendall(req.encode())

        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise IOError("connection closed during handshake")
            buf += chunk
        head, rest = buf.split(b"\r\n\r\n", 1)
        status = head.split(b"\r\n", 1)[0].decode("latin-1")
        if "101" not in status:
            raise IOError("server refused upgrade: %s" % status)
        self._buf = rest

    # ── framing ──
    def _read(self, n):
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise IOError("connection closed")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def send(self, text):
        payload = text.encode("utf-8")
        head = bytearray([0x81])  # FIN + text
        n = len(payload)
        if n < 126:
            head.append(0x80 | n)
        elif n < (1 << 16):
            head.append(0x80 | 126)
            head += struct.pack(">H", n)
        else:
            head.append(0x80 | 127)
            head += struct.pack(">Q", n)
        mask = os.urandom(4)
        head += mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(head) + masked)

    def recv(self):
        """Return the next complete text message."""
        chunks = []
        while True:
            b0, b1 = self._read(2)
            fin = b0 & 0x80
            opcode = b0 & 0x0F
            masked = b1 & 0x80
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._read(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if masked else None
            data = self._read(length) if length else b""
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))

            if opcode == 0x8:          # close
                raise IOError("server closed the connection")
            if opcode == 0x9:          # ping -> pong
                self.sock.sendall(b"\x8a\x80" + os.urandom(4))
                continue
            if opcode == 0xA:          # pong
                continue

            chunks.append(data)
            if fin:
                return b"".join(chunks).decode("utf-8", "replace")

    def close(self):
        try:
            self.sock.sendall(b"\x88\x80" + os.urandom(4))
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


# ── CDP ─────────────────────────────────────────────────────────────
def try_port(host, port):
    """Return the target list if this port speaks CDP, else None."""
    try:
        with urllib.request.urlopen(
            "http://%s:%d/json" % (host, port), timeout=4
        ) as r:
            return json.load(r)
    except Exception:
        return None


def list_targets(host, port=None):
    if port is not None:
        t = try_port(host, port)
        if t is None:
            raise SystemExit(fail_message(host, [port]))
        return t, port

    for p in PORTS:
        t = try_port(host, p)
        if t is not None:
            if p != PORTS[0]:
                print("· found the debugger on port %d" % p)
            return t, p
    raise SystemExit(fail_message(host, list(PORTS)))


def fail_message(host, ports):
    return (
        "✗ no CEF debugger on %s (tried port%s %s)\n\n"
        "  Steam's debugger binds 127.0.0.1:8080. Port 8081 is a separate\n"
        "  socat forward that SteamOS sets up and most other distros don't,\n"
        "  so on Bazzite you usually want 8080 and a local connection.\n\n"
        "  Check, in order:\n"
        "    1. Steam is running\n"
        "    2. Decky → Settings → 'Allow Remote CEF Debugging' is ON\n"
        "    3. Steam was FULLY restarted afterwards (quit from the Steam\n"
        "       menu — the flag is only read at startup)\n"
        "    4. the marker file exists:\n"
        "         ls -l ~/.steam/steam/.cef-enable-remote-debugging\n"
        "       create it by hand if not, then restart Steam again\n"
        "    5. nothing else has taken port 8080 (Syncthing is a known\n"
        "       offender):  ss -ltnp | grep 8080\n\n"
        "  For a full read-out:  bash %s\n"
        % (host, "" if len(ports) == 1 else "s",
           ", ".join(str(p) for p in ports),
           os.path.join(HERE, "cef-doctor.sh"))
    )


def evaluate(ws_url, expression):
    ws = WS(ws_url)
    try:
        ws.send(json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": True,
                "timeout": 30000,
            },
        }))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") != 1:
                continue                      # an event; ignore
            if "error" in msg:
                return "✗ protocol error: %s" % msg["error"]
            res = msg.get("result", {})
            if "exceptionDetails" in res:
                d = res["exceptionDetails"]
                return "✗ script threw: %s" % (
                    d.get("exception", {}).get("description") or d.get("text")
                )
            return res.get("result", {}).get("value") or "(no value returned)"
    finally:
        ws.close()


MAPPING_URL = "https://api.deckthemes.com/stable.json"


def load_mapping():
    """The class mapping (readable name → hashes), from the first of:
    tools/.cache/stable.json (check-selectors.py's cache), CSS Loader's
    own copy in ~/homebrew/themes, or a fresh download into the cache.
    It's the public deckthemes table; nothing about this machine is sent."""
    cache = os.path.join(HERE, ".cache", "stable.json")
    for path in (cache, os.path.expanduser("~/homebrew/themes/css_translations.json")):
        try:
            data = json.load(open(path, encoding="utf-8"))
            if isinstance(data, dict) and data and all(isinstance(v, list) for v in list(data.values())[:50]):
                return data
        except (OSError, ValueError):
            pass
    print("· no class mapping cached — fetching %s" % MAPPING_URL)
    import urllib.request
    req = urllib.request.Request(MAPPING_URL, headers={"User-Agent": "slcars-probe"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    data = json.loads(raw)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    with open(cache, "wb") as f:
        f.write(raw)
    return data


def main():
    ap = argparse.ArgumentParser(description="Dump Steam UI class names via CDP.")
    ap.add_argument("--host", default="localhost",
                    help="Steam's host (default: localhost)")
    ap.add_argument("--port", type=int, default=None,
                    help="CEF debugging port (default: probe %s)"
                         % ", ".join(str(p) for p in PORTS))
    ap.add_argument("--tab", action="append", default=None,
                    help="only tabs whose title contains this (repeatable)")
    ap.add_argument("--list", action="store_true",
                    help="list the tabs and exit")
    ap.add_argument("-o", "--out", default="slcars-dump.txt",
                    help="output file (default: slcars-dump.txt)")
    ap.add_argument("--script", default=SCRIPT,
                    help="JS to evaluate in each tab (default: dump-classes.js)")
    args = ap.parse_args()

    if not os.path.isfile(args.script):
        raise SystemExit("✗ %s not found" % args.script)
    expression = open(args.script, encoding="utf-8").read()
    if "__SLC_MAP__" in expression:
        # hash → readable module name, from the cached class mapping
        table = {}
        for names in load_mapping().values():
            readable = next((n for n in names[:-1]
                             if re.fullmatch(r"[a-z][a-z0-9]*_[A-Za-z][A-Za-z0-9-]*", n)
                             and not n.endswith("_")), None)
            if readable:
                table[names[-1]] = readable
        expression = expression.replace("__SLC_MAP__", json.dumps(table))

    found, port = list_targets(args.host, args.port)
    targets = [t for t in found if t.get("type") == "page"]

    if args.list:
        print("tabs on %s:%d\n" % (args.host, port))
        for t in targets:
            print("  %-34s %s" % (t.get("title", "?")[:34],
                                  t.get("url", "")[:70]))
        return

    if args.tab:
        picked = [t for t in targets
                  if any(p.lower() in t.get("title", "").lower()
                         for p in args.tab)]
    else:
        picked = [t for t in targets
                  if any(w.lower() in t.get("title", "").lower()
                         for w in WANTED)]
        if not picked:
            print("· none of the expected tab names matched; dumping all")
            picked = targets

    if not picked:
        raise SystemExit("✗ no matching tabs. Try --list.")

    sections = []
    for t in picked:
        title = t.get("title", "?")
        ws_url = t.get("webSocketDebuggerUrl")
        print("→ %s" % title)
        if not ws_url:
            sections.append("### %s\n(no debugger url)\n" % title)
            continue
        try:
            out = evaluate(ws_url, expression)
        except Exception as e:
            out = "✗ %s: %s" % (type(e).__name__, e)
        sections.append("\n\n%s\n### TAB: %s\n%s\n\n%s\n"
                        % ("=" * 70, title, "=" * 70, out))

    report = "".join(sections)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(report)

    print("\n✓ wrote %s (%.0f KB, %d tab(s))"
          % (os.path.abspath(args.out), len(report) / 1024, len(picked)))
    print("  Send me that file, or: cat %s" % args.out)


if __name__ == "__main__":
    main()
