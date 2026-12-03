#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# SLCARS — deploy to another machine over SSH
#
#   ./install.sh tim@192.168.1.42        # Bazzite — your own username
#   ./install.sh deck@192.168.1.42       # Steam Deck — always "deck"
#
# Copies the CSS Loader theme to ~/homebrew/themes/SLCARS and the Audio
# Loader pack to ~/homebrew/sounds/SLCARS on the target.
#
# If you're sitting AT the machine Steam runs on, use ./install-local.sh
# instead — no SSH needed.
#
# SSH must be enabled on the target first.
#   Steam Deck (Konsole, desktop mode):
#     passwd && sudo systemctl enable --now sshd
#   Bazzite — check for a ujust recipe first, since it handles the
#   firewall for you:
#     ujust | grep -i ssh
#   and fall back to the systemd route if there isn't one:
#     sudo systemctl enable --now sshd
# ─────────────────────────────────────────────────────────────────────
set -euo pipefail

TARGET="${1:-}"
if [ -z "$TARGET" ]; then
  echo "usage: $0 user@host   (e.g. tim@192.168.1.42)" >&2
  echo "       the username is whichever account runs Steam —" >&2
  echo "       'deck' on a Steam Deck, yours on Bazzite." >&2
  exit 1
fi

cd "$(dirname "$0")"

if [ ! -f SLCARS/theme.json ]; then
  echo "✗ SLCARS/theme.json not found — run this from the repo root." >&2
  exit 1
fi

if ! ssh "$TARGET" 'test -d ~/homebrew'; then
  echo "✗ ~/homebrew not found on $TARGET — Decky Loader isn't installed." >&2
  echo "  On Bazzite:  ujust setup-decky" >&2
  echo "  Elsewhere:   https://github.com/SteamDeckHomebrew/decky-loader" >&2
  exit 1
fi

echo "→ theme  → $TARGET:~/homebrew/themes/SLCARS"
ssh "$TARGET" 'mkdir -p ~/homebrew/themes'
rsync -az --delete \
  --exclude '.DS_Store' --exclude 'tools' --exclude '__pycache__' \
  SLCARS/ "$TARGET:homebrew/themes/SLCARS/"

# probe tools: outside the theme folder, refreshed on every deploy,
# runnable on the target as `slcars-probe NAME`
echo "→ tools  → $TARGET:~/.local/share/slcars/tools"
ssh "$TARGET" 'mkdir -p ~/.local/share/slcars/tools ~/.local/bin'
rsync -az --delete --exclude '.DS_Store' --exclude '__pycache__' --exclude '.cache' \
  SLCARS/tools/ "$TARGET:.local/share/slcars/tools/"
ssh "$TARGET" 'ln -sf ~/.local/share/slcars/tools/slcars-probe ~/.local/bin/slcars-probe'

if [ -f "audio/SLCARS/pack.json" ]; then
  # sounds/ is the drop folder; the pack's sfx/ is assembled from it at
  # deploy time so there's only ever one copy of each file under
  # version control.
  if compgen -G "sounds/*" > /dev/null; then
    echo "→ assembling pack from sounds/"
    mkdir -p audio/SLCARS/sfx
    rsync -a --exclude '.DS_Store' sounds/ audio/SLCARS/sfx/
  fi

  if ssh "$TARGET" 'test -d ~/homebrew/sounds'; then
    echo "→ sounds → $TARGET:~/homebrew/sounds/SLCARS"
    rsync -az --delete \
      --exclude '.DS_Store' --exclude 'SOUNDS-NEEDED.md' \
      audio/SLCARS/ "$TARGET:homebrew/sounds/SLCARS/"
  else
    echo "· skipping sounds — ~/homebrew/sounds not found on $TARGET."
    echo "  Install Audio Loader from Decky's store first, then re-run."
  fi
fi

# WATCH enables CSS Loader's file watcher so later pushes apply live,
# without a trip to the Refresh button. restorecon fixes SELinux labels
# on files that arrived from another machine — a no-op where SELinux
# isn't in use, and it saves a baffling "theme won't load" on Bazzite.
ssh "$TARGET" '
  touch ~/homebrew/themes/WATCH
  command -v restorecon >/dev/null 2>&1 && {
    restorecon -R ~/homebrew/themes/SLCARS 2>/dev/null
    [ -d ~/homebrew/sounds/SLCARS ] && restorecon -R ~/homebrew/sounds/SLCARS 2>/dev/null
  }
  true
'

echo
echo "✓ deployed."
echo "  Big Picture → Quick Access (Ctrl+2) → Decky (plug icon)"
echo "    → CSS Loader → scroll to the bottom → Refresh → enable SLCARS"
echo "    → Audio Loader → select the SLCARS pack"
echo "  Probes (on $TARGET): slcars-probe   (lists them)"
