#!/usr/bin/env python3
"""
SLCARS — check theme selectors against CSS Loader's class translations.

Steam's class names are opaque per-build hashes. CSS Loader (2.1+) lets
themes write READABLE names — `.gamepadtabbedpage_Tab` — and rewrites
them to the current hash at load time, using a mapping it downloads from
api.deckthemes.com. A readable name that isn't in that mapping is passed
through untouched and silently matches nothing.

This tool reproduces CSS Loader's rewrite exactly, so you find dead
selectors here instead of on the Deck:

    python3 SLCARS/tools/check-selectors.py
        → every class token in the theme, LIVE or DEAD

    python3 SLCARS/tools/check-selectors.py --resolve slcars-dump.txt
        → names each opaque hash from a cef-dump.py report, so you can
          see what an element actually IS (`_2w9Tp…` → mainmenu_Item)

    python3 SLCARS/tools/check-selectors.py --search Tab
        → readable names containing "Tab", to find the right one

The mapping is cached in tools/.cache/ for a day. --beta uses the beta
client's mapping instead.

Translation rules mirrored from SDH-CssLoader css_inject.py:
  · `.token` anywhere is rewritten if token is a mapping key
  · `[class*="token"]` (also ^= |= ~=) — DOUBLE quotes, single token only
  · single-quoted attribute values are never rewritten (themes use this
    to pin a hash on purpose)
  · keys are every element of each mapping array except the last; the
    last element is the current hash
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.normpath(os.path.join(HERE, ".."))
CACHE = os.path.join(HERE, ".cache")

URLS = {
    "stable": "https://api.deckthemes.com/stable.json",
    "beta": "https://api.deckthemes.com/beta.json",
}

# CSS Loader's own token patterns
DOT_TOKEN = re.compile(r"\.([_a-zA-Z]+[_a-zA-Z0-9-]*)")
ATTR_TOKEN = re.compile(r'\[class[*^|~]="([_a-zA-Z0-9-]*)"\]')

# Things that look like class tokens but are Valve's literal, untranslated
# names, or ours. Seen in live dumps; never in the mapping, always valid.
LITERAL_OK = {
    "BasicUI", "GamepadMode", "WideWindow", "Panel", "Focusable",
    "ModalOverlayContent", "ModalOverlayBackground", "FullModalOverlay",
    "DialogButton", "PageListColumn", "DialogContentTransition", "Active",
    "noOpinionatedGlobalStyles", "avatar", "avatarHolder", "avatarStatus",
    "avatarFrame", "no-drag", "gpfocus", "gpfocuswithin", "online",
    "friendsui-container", "SliderControl", "SliderTrack", "FillArea",
    "DownloadArrow", "X-Small",
}
OURS = re.compile(r"^slc-")


def load_mapping(branch, max_age=86400):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "%s.json" % branch)
    if not (os.path.isfile(path) and time.time() - os.path.getmtime(path) < max_age):
        print("· fetching %s" % URLS[branch], file=sys.stderr)
        req = urllib.request.Request(URLS[branch], headers={"User-Agent": "slcars-check"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
    raw = json.load(open(path, encoding="utf-8"))

    forward = {}   # alias -> current hash   (what CSS Loader does)
    groups = {}    # alias -> group key
    reverse = {}   # any hash/alias -> group key
    for gid, arr in raw.items():
        if not arr:
            continue
        current = arr[-1]
        for a in arr[:-1]:
            forward[a] = current
            groups[a] = gid
        for a in arr:
            reverse[a] = gid
    return raw, forward, groups, reverse


def readable(raw, gid):
    """Best human name for a group: the bare module_Name form NXE uses."""
    arr = raw.get(gid, [])
    for a in arr:
        if re.fullmatch(r"[a-z0-9]+_[A-Za-z0-9]+", a):
            return a
    for a in arr:
        if re.fullmatch(r"_?[A-Za-z0-9]{8}_[A-Za-z0-9]+", a):
            return a.lstrip("_")
    return gid


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def css_files():
    for root, dirs, files in os.walk(THEME):
        dirs[:] = [d for d in dirs if d not in ("tools", "fonts", "backgrounds")]
        for f in sorted(files):
            if f.endswith(".css"):
                yield os.path.join(root, f)


def cmd_check(forward, raw, groups):
    live, dead, literal = {}, {}, {}
    for path in css_files():
        rel = os.path.relpath(path, THEME)
        css = strip_comments(open(path, encoding="utf-8").read())
        # drop url(...) and quoted strings that aren't class attrs, so
        # file extensions like .woff2 don't register as classes
        scrub = re.sub(r"url\([^)]*\)", "", css)
        tokens = [(m.group(1), "dot") for m in DOT_TOKEN.finditer(scrub)]
        tokens += [(m.group(1), "attr") for m in ATTR_TOKEN.finditer(scrub)]
        for tok, kind in tokens:
            if re.fullmatch(r"\d.*", tok):
                continue
            bucket = (
                live if tok in forward
                else literal if (tok in LITERAL_OK or OURS.match(tok))
                else dead
            )
            bucket.setdefault(tok, set()).add(rel)

    # tokens inside [class*="…"] that CSS Loader WON'T touch (single quotes,
    # or values that aren't a bare token) — flag them, they're usually bugs
    unquoted = []
    for path in css_files():
        rel = os.path.relpath(path, THEME)
        for m in re.finditer(r"\[class[*^|~$]?='([^']*)'\]", strip_comments(open(path).read())):
            unquoted.append((rel, m.group(0)))

    def show(title, d, mark, extra=None):
        print("\n%s %s (%d)" % (mark, title, len(d)))
        for tok in sorted(d):
            where = ", ".join(sorted(d[tok]))
            tail = ("  → %s" % extra(tok)) if extra else ""
            print("   %-46s %s%s" % (tok, where, tail))

    show("LIVE — CSS Loader will translate these", live, "✓",
         lambda t: forward[t])
    show("LITERAL — Valve's untranslated names, or ours", literal, "·")
    show("DEAD — not in the mapping; will match nothing", dead, "✗")
    if unquoted:
        print("\n⚠ single-quoted class attributes (never translated — fine only"
              " if you meant to pin a hash):")
        for rel, s in unquoted:
            print("   %s  %s" % (rel, s))

    total = len(live) + len(dead)
    pct = (100.0 * len(live) / total) if total else 0
    print("\n%d translatable, %d dead → %.0f%% of mapped-style selectors live"
          % (len(live), len(dead), pct))
    return 1 if dead else 0


def cmd_resolve(dump_path, raw, reverse):
    text = open(dump_path, encoding="utf-8", errors="replace").read()
    sections = re.split(r"^### TAB: (.+)$", text, flags=re.M)
    # sections = [pre, title1, body1, title2, body2, …]
    for i in range(1, len(sections), 2):
        title, body = sections[i].strip(), sections[i + 1]
        hashes = set(re.findall(r"(?<![\w-])(_?[A-Za-z0-9][A-Za-z0-9_-]{14,})(?![\w-])", body))
        hashes = {h for h in hashes if not h.startswith("--") and not re.fullmatch(r"[a-z]+(-[a-z]+)*", h)}
        named, unknown = [], []
        for h in sorted(hashes):
            g = reverse.get(h)
            (named if g else unknown).append((h, g))
        print("\n═══ %s — %d of %d hashes resolved ═══"
              % (title, len(named), len(named) + len(unknown)))
        for h, g in sorted(named, key=lambda x: readable(raw, x[1]).lower()):
            print("   %-30s %s" % (h, readable(raw, g)))
        if unknown:
            print("   … %d unresolved (beta client? try --beta)" % len(unknown))


def cmd_search(term, raw):
    term_l = term.lower()
    hits = sorted({readable(raw, g) for g, arr in raw.items()
                   if any(term_l in a.lower() for a in arr)})
    for h in hits[:200]:
        print("   " + h)
    print("\n%d match(es)%s" % (len(hits), " (first 200 shown)" if len(hits) > 200 else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--beta", action="store_true", help="use the beta-client mapping")
    ap.add_argument("--resolve", metavar="DUMP", help="name the hashes in a cef-dump.py report")
    ap.add_argument("--search", metavar="TERM", help="find readable names containing TERM")
    ap.add_argument("--refresh", action="store_true", help="ignore the cached mapping")
    a = ap.parse_args()

    raw, forward, groups, reverse = load_mapping(
        "beta" if a.beta else "stable", max_age=0 if a.refresh else 86400)

    if a.resolve:
        cmd_resolve(a.resolve, raw, reverse)
    elif a.search:
        cmd_search(a.search, raw)
    else:
        sys.exit(cmd_check(forward, raw, groups))


if __name__ == "__main__":
    main()
