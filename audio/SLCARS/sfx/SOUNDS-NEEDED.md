# SLCARS — sound status

Drop files in **`sounds/`** at the repo root. `install.sh` copies them
into this folder as it deploys, so this directory holds no committed
audio — `sounds/` is the single source of truth.

Mappings live in `../pack.json`. A mapping whose file is missing just
falls back to Steam's own sound, so a partial pack is always safe.

## Assigned

Nine files cover 21 of the 33 Steam UI sounds.

| Your file | Length | Fires on |
|---|---|---|
| `cursor-move.mp3` | 144 ms | Every navigation move, tile scroll, friend online/in-game |
| `scroll.mp3` | 600 ms | Switching library tab |
| `open.mp3` | 360 ms | Opening a game page, a pop-up, or the Steam / Quick Access menu |
| `game-close.mp3` | 432 ms | Leaving a game page, dismissing a pop-up, closing those menus |
| `game-launch.mp3` | 360 ms | Launching a game |
| `disabled.mp3` | 168 ms | Hitting the end of a list |
| `error.mp3` | 840 ms | Negative confirmation |
| `complete.mp3` | 1680 ms | Achievement unlocked |
| `notification.mp3` | 360 ms | Toasts, chat messages, @-mentions |

Two assignments are worth a second look once you hear them on hardware:

- **`error.mp3` is on `confirmation_negative.wav`, not the overscroll
  bump.** At 840 ms it's too long for the bump, which fires every time
  you push past the end of a row — that would get maddening fast. So
  `disabled.mp3` took the bump instead. The docs list
  `confirmation_negative.wav` as "unknown or unused", so `error.mp3` may
  turn out never to play. If you'd rather hear it than not, swap the two.
- **`cursor-move.mp3` at 144 ms** is roughly double the ideal for the
  navigation blip. It'll sound right stepping through a menu and may
  slur when you hold a direction to scroll a long library. Worth
  checking before deciding whether to cut a shorter variant.

## Still open

Six sounds are left on Steam's defaults, listed in `ignore`. All six
fire often, so they want to be short:

| Steam sound | Fires on | Budget |
|---|---|---|
| `deck_ui_default_activation.wav` | Selecting / confirming anything | under 150 ms |
| `deck_ui_typing.wav` | Every keystroke on the OSK | **under 40 ms** |
| `deck_ui_slider_up.wav` / `_down.wav` | Dragging a slider — repeats while dragging | **under 50 ms**, a matched pair pitched up and down |
| `deck_ui_switch_toggle_on.wav` / `_off.wav` | Flipping a switch | under 150 ms, same timbre, two pitches |
| `deck_ui_volume.wav` | Confirming volume | under 300 ms |

`deck_ui_default_activation.wav` is the big absence — it's the sound of
every button press, and right now it's still Steam's. None of the nine
fits: `open.mp3` at 360 ms is too long to hear on every press, and using
`cursor-move.mp3` would make selecting indistinguishable from moving.

To wire a new file up: drop it in `sounds/`, remove the Steam filename
from `ignore` in `pack.json`, and add a mapping line.

## Left alone deliberately

Five of Steam's sounds the docs list as unused, so they stay in
`ignore`: `bumper_end.wav`, `confirmation_positive.wav`,
`deck_ui_misc_01.wav`, `deck_ui_misc_08.wav`, `pop_sound.wav`.

## Format notes

Your files are 48 kHz stereo MP3, which Audio Loader accepts — mappings
exist precisely so the extension doesn't have to match Steam's.

Two things worth doing if you revisit them:

- **Mono.** These play through the Deck's small speakers; any stereo
  width in a short blip smears rather than widens.
- **Peak around −12 dBFS.** UI sounds mastered to full scale are tiring
  over a session, and they'll bury a music pack if you add one.

Neither is blocking. Don't re-render on my say-so — judge it on hardware.

## Music

A menu music pack is a **separate** pack: another folder in
`~/homebrew/sounds/` with `"music": true` and a single `menu_music.mp3`,
looping whenever no game is running. The docs ask for it ~10 dB under
the UI sounds so the blips still cut through.
