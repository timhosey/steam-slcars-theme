#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# SLCARS — work out why the CEF debug port isn't answering.
#
#   bash SLCARS/tools/cef-doctor.sh
#
# Run it on the machine Steam is on, with Steam RUNNING. Read-only:
# it inspects and reports, it changes nothing.
#
# Two things have to be true:
#
#   1. Steam was STARTED with a marker file named
#      .cef-enable-remote-debugging in its install directory. Decky's
#      toggle creates it, but the flag is only read at startup.
#
#   2. You connect to the right port. Steam binds 127.0.0.1:8080.
#      Port 8081 — the one the DeckThemes docs name — is a separate
#      socat forward (steam-web-debug-portforward@.service) that
#      re-exposes 8080 on 0.0.0.0 for REMOTE machines. SteamOS sets
#      that up; Bazzite and most distros don't. Locally, use 8080.
# ─────────────────────────────────────────────────────────────────────

MARKER=".cef-enable-remote-debugging"
ok()   { printf '  \033[32m✓\033[0m %s\n' "$1"; }
bad()  { printf '  \033[31m✗\033[0m %s\n' "$1"; }
info() { printf '    %s\n' "$1"; }
hdr()  { printf '\n\033[1m── %s\033[0m\n' "$1"; }

echo "═══ SLCARS CEF doctor ═══"

# ── 1. is Steam even running ────────────────────────────────────────
hdr "Steam process"
if pgrep -x steam > /dev/null 2>&1 || pgrep -f 'steamwebhelper' > /dev/null 2>&1; then
  ok "Steam is running"
  exe=$(readlink -f "/proc/$(pgrep -x steam | head -1)/exe" 2>/dev/null)
  [ -n "$exe" ] && info "binary: $exe"
  if pgrep -f 'app/com.valvesoftware.Steam' > /dev/null 2>&1; then
    info "looks like the FLATPAK Steam"
  fi
else
  bad "Steam does not appear to be running — start it first"
fi

# ── 2. what is listening ────────────────────────────────────────────
hdr "Listening ports"
listener=""
if command -v ss > /dev/null 2>&1; then
  listener=$(ss -ltnp 2>/dev/null | awk 'NR>1')
elif command -v netstat > /dev/null 2>&1; then
  listener=$(netstat -ltnp 2>/dev/null | awk 'NR>2')
fi

if [ -z "$listener" ]; then
  info "(couldn't enumerate sockets — ss/netstat missing)"
else
  hits=$(printf '%s\n' "$listener" | grep -E ':(80[0-9][0-9]|9222)\b')
  if [ -n "$hits" ]; then
    ok "something is listening on a likely debug port:"
    printf '%s\n' "$hits" | sed 's/^/      /'
  else
    bad "nothing listening on 8080-8099 or 9222"
  fi
  steamports=$(printf '%s\n' "$listener" | grep -iE 'steam' | head -8)
  if [ -n "$steamports" ]; then
    info ""
    info "ports Steam does hold open:"
    printf '%s\n' "$steamports" | sed 's/^/      /'
  fi
fi

# ── 3. can we actually fetch it ─────────────────────────────────────
hdr "Probing the debug endpoint"
found_port=""
for p in 8081 8080 8082 9222; do
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 \
         "http://localhost:$p/json/version" 2>/dev/null)
  case "$code" in
    200) ok "port $p answers (HTTP 200)"; found_port=$p ;;
    000) : ;;  # nothing there
    *)   bad "port $p answered HTTP $code"
         info "$(curl -s --max-time 2 "http://localhost:$p/json/version" | head -c 200)" ;;
  esac
done
[ -z "$found_port" ] && bad "no debug endpoint found on 8081/8080/8082/9222"

# ── 3b. the socat forward that puts 8080 onto 8081 ──────────────────
hdr "Port-forward service (only needed for REMOTE access)"
if command -v systemctl > /dev/null 2>&1; then
  unit=$(systemctl list-units --all --no-legend --no-pager 2>/dev/null \
         | grep -o 'steam-web-debug-portforward[^ ]*' | head -1)
  if [ -n "$unit" ]; then
    state=$(systemctl is-active "$unit" 2>/dev/null)
    if [ "$state" = "active" ]; then
      ok "$unit is active — 8081 should work"
    else
      bad "$unit exists but is $state"
      info "that's why 8081 refuses connections"
      info "you don't need it if you're on this machine — use 8080"
    fi
  else
    info "no steam-web-debug-portforward unit on this system"
    info "normal off SteamOS. 8081 won't work; 8080 locally will."
  fi
fi

# ── 4. the marker file, in every place Steam might live ─────────────
hdr "Marker file ($MARKER)"
CANDIDATES="
$HOME/.steam/steam
$HOME/.steam/root
$HOME/.local/share/Steam
$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam
$HOME/.var/app/com.valvesoftware.Steam/data/Steam
/usr/share/steam
"
any_dir=0
for d in $CANDIDATES; do
  [ -d "$d" ] || continue
  any_dir=1
  if [ -e "$d/$MARKER" ]; then
    ok "present  $d/$MARKER"
  else
    bad "MISSING  $d/$MARKER"
  fi
done
[ "$any_dir" -eq 0 ] && bad "found no Steam install directory at all"

# ── 5. Flatpak? ─────────────────────────────────────────────────────
hdr "Install type"
if command -v flatpak > /dev/null 2>&1 && \
   flatpak list --app 2>/dev/null | grep -qi valvesoftware.Steam; then
  ok "Flatpak Steam is installed"
  info "its Steam dir is ~/.var/app/com.valvesoftware.Steam/.local/share/Steam"
  info "Decky usually targets the NATIVE path, so its toggle may be a no-op"
else
  info "no Flatpak Steam found — looks like a native install"
fi
if command -v rpm-ostree > /dev/null 2>&1; then
  if rpm-ostree status 2>/dev/null | grep -qi steam; then
    ok "Steam is layered into the image (native)"
  fi
fi

# ── 6. Decky ────────────────────────────────────────────────────────
hdr "Decky"
if [ -d "$HOME/homebrew" ]; then
  ok "~/homebrew exists"
  [ -d "$HOME/homebrew/themes/SLCARS" ] && ok "SLCARS theme is installed" \
    || bad "SLCARS theme not found in ~/homebrew/themes"
else
  bad "~/homebrew missing — Decky isn't installed"
fi

# ── verdict ─────────────────────────────────────────────────────────
hdr "What to do"
if [ -n "$found_port" ]; then
  cat <<EOF
  The endpoint is up on port $found_port. Run:

      python3 SLCARS/tools/cef-dump.py --port $found_port
EOF
else
  cat <<EOF
  No debug endpoint anywhere. Create the marker file by hand in
  whichever Steam directory was marked MISSING above, then FULLY
  restart Steam — quit from the Steam menu, don't just close the
  window. The flag is only read at startup.

      touch ~/.steam/steam/$MARKER

  Flatpak Steam instead:

      touch ~/.var/app/com.valvesoftware.Steam/.local/share/Steam/$MARKER

  Then re-run this script.

  Still nothing? Check that port 8080 isn't already taken — Syncthing
  is a known offender, and CEF will silently not bind if it is:

      ss -ltnp | grep 8080
EOF
fi
echo
