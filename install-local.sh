#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# SLCARS — install on THIS machine
#
# For Bazzite, ChimeraOS, a Steam Deck in desktop mode, or any Linux box
# running Decky Loader. Run it from the repo root, on the machine Steam
# is running on:
#
#   ./install-local.sh
#
# No SSH, no root, no rpm-ostree. Everything lands in ~/homebrew, which
# is ordinary writable home directory even on an immutable distro.
# ─────────────────────────────────────────────────────────────────────
set -euo pipefail

cd "$(dirname "$0")"

THEMES="$HOME/homebrew/themes"
SOUNDS="$HOME/homebrew/sounds"

if [ ! -f SLCARS/theme.json ]; then
  echo "✗ SLCARS/theme.json not found — run this from the repo root." >&2
  exit 1
fi

if [ ! -d "$HOME/homebrew" ]; then
  echo "✗ ~/homebrew does not exist, so Decky Loader isn't installed." >&2
  echo "  On Bazzite:  ujust setup-decky" >&2
  echo "  Elsewhere:   https://github.com/SteamDeckHomebrew/decky-loader" >&2
  exit 1
fi

# ── theme ──────────────────────────────────────────────────────────
echo "→ theme  → $THEMES/SLCARS"
mkdir -p "$THEMES"
rsync -a --delete --exclude '.DS_Store' --exclude 'tools' --exclude '__pycache__' \
  SLCARS/ "$THEMES/SLCARS/"

# ── probe tools ────────────────────────────────────────────────────
# Kept out of the theme folder (CSS Loader doesn't need them). Every
# install refreshes them, so new probes arrive without copying, and
# `slcars-probe NAME` runs one from anywhere.
TOOLS_DIR="$HOME/.local/share/slcars/tools"
BIN_DIR="$HOME/.local/bin"
echo "→ tools  → $TOOLS_DIR"
mkdir -p "$TOOLS_DIR" "$BIN_DIR"
rsync -a --delete --exclude '.DS_Store' --exclude '__pycache__' --exclude '.cache' \
  SLCARS/tools/ "$TOOLS_DIR/"
ln -sf "$TOOLS_DIR/slcars-probe" "$BIN_DIR/slcars-probe"
case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "· $BIN_DIR isn't on your PATH — run probes as $BIN_DIR/slcars-probe" ;;
esac

# ── sound pack ─────────────────────────────────────────────────────
if [ -f audio/SLCARS/pack.json ]; then
  if compgen -G "sounds/*" > /dev/null; then
    echo "→ assembling pack from sounds/"
    mkdir -p audio/SLCARS/sfx
    rsync -a --exclude '.DS_Store' sounds/ audio/SLCARS/sfx/
  fi

  if [ -d "$SOUNDS" ]; then
    echo "→ sounds → $SOUNDS/SLCARS"
    rsync -a --delete \
      --exclude '.DS_Store' --exclude 'SOUNDS-NEEDED.md' \
      audio/SLCARS/ "$SOUNDS/SLCARS/"
  else
    echo "· skipping sounds — ~/homebrew/sounds not found."
    echo "  Install Audio Loader from Decky's store first, then re-run."
  fi
fi

# ── live reload ────────────────────────────────────────────────────
# A WATCH file in the themes folder turns on CSS Loader's file watcher,
# so later runs apply without a trip to the Refresh button.
touch "$THEMES/WATCH"

# ── SELinux ────────────────────────────────────────────────────────
# Files copied in from another machine can arrive without a sensible
# label. Harmless to run, and it saves a confusing "theme won't load".
if command -v restorecon > /dev/null 2>&1; then
  restorecon -R "$THEMES/SLCARS" 2>/dev/null || true
  [ -d "$SOUNDS/SLCARS" ] && restorecon -R "$SOUNDS/SLCARS" 2>/dev/null || true
fi

echo
echo "✓ installed."
echo "  Big Picture → Quick Access (Ctrl+2) → Decky (plug icon)"
echo "    → CSS Loader → scroll to the bottom → Refresh → enable SLCARS"
echo "    → Audio Loader → select the SLCARS pack"
echo "  Probes: slcars-probe   (lists them)"
