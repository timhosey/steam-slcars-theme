#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# SLCARS — fetch the Antonio typeface into fonts/
#
# Antonio (SIL Open Font License 1.1) is the closest free stand-in for
# the Swiss-condensed faces the LCARS panels used.
#
# Antonio is a VARIABLE font. Google serves one file per *subset*, not
# one per weight — ask for 400, 600 and 700 and you get the same URL
# three times over. So this pulls the two subsets (latin, latin-ext)
# and shared.css declares each with a `font-weight: 400 700` range,
# letting the variable axis cover every weight the theme asks for.
#
# Run it on your own machine, then deploy — the target box needs no
# network access for this.
# ─────────────────────────────────────────────────────────────────────
set -euo pipefail

cd "$(dirname "$0")/.."
mkdir -p fonts

# A browser UA is required, or Google serves legacy TTF instead of woff2.
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
CSS_URL='https://fonts.googleapis.com/css2?family=Antonio:wght@400;600;700'

echo "→ asking Google Fonts which files to pull"
css=$(curl -fsSL -A "$UA" "$CSS_URL")

# Pair each @font-face's subset comment with its URL, then drop the
# duplicates the per-weight blocks produce. Output: "<subset> <url>".
pairs=$(printf '%s\n' "$css" | awk '
  /^\/\*/ {
    s = $0
    sub(/^\/\* */, "", s); sub(/ *\*\/$/, "", s)
    subset = s
    next
  }
  /src: *url\(/ {
    if (match($0, /https:[^)]+/)) {
      url = substr($0, RSTART, RLENGTH)
      if (!(url in seen)) { seen[url] = 1; print subset, url }
    }
  }
')

if [ -z "$pairs" ]; then
  echo "✗ no font URLs found in the stylesheet." >&2
  echo "  Google may have changed its response format. Download Antonio" >&2
  echo "  manually from https://fonts.google.com/specimen/Antonio and" >&2
  echo "  save the woff2 files into fonts/." >&2
  exit 1
fi

count=0
while read -r subset url; do
  [ -z "$subset" ] && continue
  out="fonts/Antonio-${subset}.woff2"
  echo "→ ${out#fonts/}  ($subset)"
  curl -fsSL -A "$UA" "$url" -o "$out"

  # Reject anything that isn't really a woff2 — an error page saved
  # under a .woff2 name fails silently at render time, which is a
  # miserable thing to debug.
  if [ "$(head -c 4 "$out")" != "wOF2" ]; then
    echo "✗ $out is not a woff2 file (bad magic bytes)." >&2
    rm -f "$out"
    exit 1
  fi
  count=$((count + 1))
done <<< "$pairs"

echo
echo "✓ $count subset(s) in fonts/:"
ls -lh fonts/*.woff2

cat <<'NOTE'

Note: these are variable-font files covering weights 400–700. shared.css
declares them with a weight range, so don't add per-weight @font-face
rules — there are no per-weight files to point them at.
NOTE
