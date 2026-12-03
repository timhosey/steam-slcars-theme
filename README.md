# SLCARS

An LCARS treatment of the Steam Deck UI — Decky CSS Loader theme plus a
companion Audio Loader sound pack.

```
prototype/index.html    interactive mock of eleven surfaces, with live controls
SLCARS/                 the CSS Loader theme   → ~/homebrew/themes/SLCARS
audio/SLCARS/           the Audio Loader pack  → ~/homebrew/sounds/SLCARS
sounds/                 drop .mp3/.wav here; the installers assemble the pack
install-local.sh        install on this machine (no SSH)
install.sh              push to another machine over SSH
```

Start with the prototype. It's a standalone HTML file that mocks the Deck
UI in LCARS and lets you drag the palette and geometry around until it
looks right. The theme's tokens are named to match it one-for-one, so
anything you settle there transfers by editing `SLCARS/shared.css`.

---

## Install

Works on Bazzite, a Steam Deck, or any Linux box running Decky — the
theme lives entirely in `~/homebrew`, so an immutable distro needs no
special handling and nothing touches `rpm-ostree`.

### 1. Prerequisites, on the machine Steam runs on

Decky Loader, plus **CSS Loader** and (for sound) **Audio Loader** from
Decky's store. On Bazzite there's a recipe for Decky itself:

```bash
ujust setup-decky
```

Then in Big Picture: Quick Access (`Ctrl+2`) → the plug icon → store
icon, top right → search for each and install.

> On Linux, CSS Loader is **only** available through Decky — the
> standalone installer on deckthemes.com is Windows-only.

### 2. Fetch the font (on this machine, optional)

```bash
./SLCARS/tools/get-fonts.sh
```

Pulls Antonio into `SLCARS/fonts/`. Skip it and the theme silently falls
back to Oswald / Arial Narrow — no error, but the condensed Okuda
lettering is most of the look, so it's worth the one command.

Antonio is a **variable** font, and Google splits it by character subset
rather than by weight — asking for 400, 600 and 700 returns the same two
files three times over. So you get `Antonio-latin.woff2` and
`Antonio-latin-ext.woff2`, each declared in `shared.css` with a
`font-weight: 400 700` range that the variable axis fills in. Don't add
per-weight `@font-face` rules; there are no per-weight files to point
them at.

The theme also ships a default background at
`SLCARS/backgrounds/starfield.jpg`, used by the Custom Background patch.
It's generated, not photographed, and you can re-roll or re-tune it:

```bash
python3 SLCARS/tools/make-starfield.py
```

### 3. Deploy

**If the repo is already on the Bazzite box** — clone it there, or copy
it over on a stick — just run:

```bash
./install-local.sh
```

**To push from this Mac over SSH**, enable sshd on Bazzite first. Check
for a `ujust` recipe, which handles the firewall too:

```bash
ujust | grep -i ssh
```

If there isn't one, the plain systemd route works:

```bash
sudo systemctl enable --now sshd
```

Then, from the repo root here — **your own username, not `deck`**:

```bash
./install.sh tim@192.168.1.42
```

### 4. Enable it

Big Picture → Quick Access → Decky → **CSS Loader** → scroll to the
bottom → **Refresh** → enable SLCARS. Sounds: **Audio Loader** → pick
the SLCARS pack.

Both installers drop a `WATCH` file in the themes folder, which turns on
CSS Loader's file watcher — later runs apply live, no Refresh needed.
They also run `restorecon` where it exists, so SELinux labels on files
copied in from another machine don't quietly stop the theme loading.

### If CSS Loader says "Image Picker specified image does not exist"

An `image-picker` component's `default` names a path that isn't there.
The path is relative to `~/homebrew/themes`, so
`SLCARS/backgrounds/starfield.jpg` means
`~/homebrew/themes/SLCARS/backgrounds/starfield.jpg`. CSS Loader checks
it when the theme loads, whether or not the patch is switched on.

Confirm the file arrived:

```bash
ls -l ~/homebrew/themes/SLCARS/backgrounds/
```

### If Big Picture shows "Something went wrong while displaying this content"

That's the known failure mode for a bad CSS Loader theme, and Bazzite's
own docs call it out. Recover by disabling SLCARS in CSS Loader, or if
the UI is too broken to navigate, from a terminal:

```bash
rm -rf ~/homebrew/themes/SLCARS && systemctl --user restart app-steam@autostart.service
```

---

## The patches

Ten options, all changeable from Quick Access with no file editing.
CSS Loader renders each as a dropdown, slider or checkbox and swaps
which file gets injected.

| Patch | Options | Default |
|---|---|---|
| Colour Palette | TNG · LCARS 24 · Voyager · DS9 · Red Alert | TNG |
| Hero Art | Viewscreen (experimental) · Off · Stock | Stock |
| Frame Rail | on / off | on |
| Rail Side | Left / Right | Left |
| Elbow Sweep | Square · Hard · Standard · Soft | Standard |
| Scanlines | on / off | off |
| Live Activity Bars | on / off | on |
| Uppercase Everything | on / off | on |
| Custom Accent | colour picker | off |
| Custom Background | image picker | off |

Adding a palette is three steps: a file in `palettes/`, an entry under
`"Colour Palette"` in `theme.json`, done. Each one only redefines
`--c1`…`--c6`, `--slc-fg` and `--slc-ink` — nothing else in the theme
mentions a literal colour.

---

## How the frame works

CSS can't add DOM, so the elbow and the coded side rail are drawn with
two pseudo-elements on Steam's root container. The rail's stack of
blocks is a single `linear-gradient` using paired hard stops — two
colour stops at the same position give a crisp edge instead of a
gradient, and void-coloured bands between them make the hairline gaps.
The elbow is that element's `border-top-left-radius`, given an elliptical
value so the sweep is wider than it is tall, as Okuda drew them.

Everything is sized from six custom properties in `shared.css`:

```css
--slc-elbow      /* outer sweep radius  */
--slc-elbow-in   /* inner notch radius  */
--slc-rail       /* rail width          */
--slc-bar        /* standard bar height */
--slc-gap        /* gap between plates  */
--slc-cap        /* pill radius, derived from --slc-bar */
```

---

## How the selectors work

Steam's class names are **opaque per-build hashes** — a live dump of
Bazzite Big Picture shows `div._1mfQu39T7gxcr0KSHso6_A`, not
`gamepadui_SteamUIPopupWindow`. They're regenerated with each client
build, so they can never be written into a theme directly.

CSS Loader (2.1+) solves this. Themes write **readable** names, and at
load time CSS Loader rewrites them to the current hashes using a mapping
it downloads from `api.deckthemes.com/stable.json` (or `beta.json` for
the beta client), cached at `~/homebrew/themes/css_translations.json`:

```css
.quickaccessmenu_Tab.quickaccessmenu_Selected { … }   /* what you write  */
._1S76C3gQf4oOTbLdTMVH0m._2QHMua1-KysYKpszTPAW_O { … } /* what Steam sees */
```

This is how the established themes (NXE Deck, tvOS Deck, Always Show
Game Titles) work, and it means the theme repairs itself after a Steam
update as soon as DeckThemes refreshes the table — usually within days.

The rules, read from CSS Loader's `css_inject.py`:

- Any `.module_Name` token is rewritten **if it's in the mapping**. If
  it isn't, it passes through untouched and silently matches nothing.
- Double-quoted `[class*="…"]` values (also `^=`, `|=`, `~=`) are
  rewritten the same way. Single-quoted ones are never touched — themes
  use that deliberately to pin a hash.
- Valve's few hand-written classes — `BasicUI`, `GamepadMode`, `Panel`,
  `Focusable`, `gpfocus`, `ModalOverlayContent` — are real names and
  used as-is.

### Checking selectors before you deploy

```bash
python3 SLCARS/tools/check-selectors.py
```

Reproduces CSS Loader's rewrite against the live mapping and lists every
class token in the theme as **live**, **literal** or **dead**. Exits
non-zero if anything is dead. The current theme: 192 live, 0 dead.

Two more modes:

```bash
python3 SLCARS/tools/check-selectors.py --search Slider
```

```bash
python3 SLCARS/tools/check-selectors.py --resolve slcars-dump.txt
```

`--search` finds the right readable name. `--resolve` takes a dump from
`cef-dump.py` and names every hash in it — `_2w9TpQwx… → mainmenu_Item`
— which is how you find out what an element on screen actually is.

### Previewing without a Steam machine

```bash
python3 SLCARS/tools/preview.py
```

Builds `prototype/preview-frame.html` and `prototype/preview-menu.html`:
the real theme CSS applied to a DOM skeleton copied from a live Big
Picture dump, with the bundled font inlined. It checks geometry and
syntax only. Steam's own base styles aren't there, so a surface can
look right here and still need work on the device. But a frame that
doesn't draw here won't draw on the device either.

That's how the first build's missing frame turned up. The gradient
stops were written `colour 0, 38px,` with a comma. A comma turns the
second length into a colour *hint*, and a gradient that ends on a hint
is invalid, so the browser silently drops the whole `background`.
Two-position stops take no comma: `colour 0 38px`.

### Points Shop keyboard skins

Steam lets you equip keyboard themes from the Points Shop. They paint
the keys with their own borders, glows, background images and effect
layers. `css/keyboard.css` overrides every key property the skins
touch. Anything a skin sets that the theme doesn't, the skin keeps.

### Known fault: the Steam menu

The mapping is wrong for `mainmenu_Item`, `ItemOuter`, `ItemIcon`,
`ItemLabel`, `Active` and `ActiveDot`: they translate to hashes that
don't exist in the live client (the live hashes appear in the table only
as *old* aliases). The tvOS Deck theme documents the same bug.
`mainmenu_Menu` and `mainmenu_Container` translate correctly, so
`css/mainmenu.css` reaches the items structurally from there, and finds
the active one with `:has()` — it's the only item with a third child.

### Steam's design-system variables

The other big lever. Steam drives much of its colour through custom
properties — a 12-step Radix-style ramp per hue (`--color-accent-1…12`,
`--color-greyneutral-*`, `--color-blue-*`), plus `--font-family`,
`--text-color`, `--menu-background`, `--keycap-bg` and more.
`shared.css` re-points them at the palette slots, using `color-mix()` to
derive full ramps from `--c1…--c6`, so the palette chooser recolours UI
no selector reaches. The dump tool lists every variable with its live
value.

### The engine is modern

Steam's own stylesheets use relative colour syntax
(`rgb(from var(--x) r g b / 50%)`), which needs Chromium 119 or later.
`:is()`, `:has()`, `color-mix()` and `inset` are all safe. Older theming
guides that warn about **CEF 85** are years out of date.

---

## Inspecting the live UI

Steam's UI *is* a Chromium app — Valve embeds CEF and builds the
interface as a web page inside it. Turning on remote debugging makes
Steam expose the Chrome DevTools Protocol. You never open Big Picture
"in" a browser; it keeps running as Steam, and you attach from outside.

First, once: **Decky → Settings → Allow Remote CEF Debugging**, then
**fully quit and restart Steam** — the flag is only read at startup.

#### A note on ports, because the docs mislead

Steam's debugger binds **`127.0.0.1:8080`**. The `8081` that the
DeckThemes docs tell you to use is a *separate* socat forward
(`steam-web-debug-portforward@.service`) that re-exposes 8080 on
`0.0.0.0` so **other machines** can reach it. SteamOS sets that service
up. Bazzite and most other distros don't, so 8081 refuses connections
there while 8080 is working fine all along.

#### The easy way — no browser

Both installers copy the tools to `~/.local/share/slcars/tools` on the
Steam machine (outside the theme folder, refreshed on every install) and
link a `slcars-probe` command into `~/.local/bin`. With the screen you
care about open:

```bash
slcars-probe
```

lists the probes, and

```bash
slcars-probe page
```

runs one and writes `slcars-page.txt` to the current folder (`-o` picks
another name). The probes:

| name | what it reports |
|---|---|
| `page` | the content area's tree with readable class names, box sizes, colours, radii; plus every tab header row |
| `point` | everything drawn at a spot, top first, pseudo-elements and `pointer-events: none` layers included (edit `POINTS`) |
| `menus` | the Steam menu's and QAM's box model |
| `hero` | the home backdrop, sampled over 12 s |
| `avatar` | the header avatar and what could trap or clip it |
| `classes` | the full class dump below (`dump-classes.js`) |

Readable names come from the deckthemes class mapping: the cached copy
from `check-selectors.py`, else CSS Loader's own copy, else a fresh
download of the public table.

Underneath, `slcars-probe` runs `cef-dump.py`, which you can also call
directly:

```bash
python3 SLCARS/tools/cef-dump.py
```

It probes 8080, 8081, 8082 and 9222, runs `dump-classes.js` in each
Steam UI tab, and writes `slcars-dump.txt`: every CSS custom property
with its live value, Valve's stable classes, full-viewport elements, the
outer DOM skeleton, and the opaque hashes — which `check-selectors.py
--resolve` then turns back into names.

```bash
python3 SLCARS/tools/cef-dump.py --list
```

The QuickAccess and MainMenu tabs only render real content while
they're open, so open each one before dumping it.

#### When it can't connect

```bash
bash SLCARS/tools/cef-doctor.sh
```

Read-only. Reports whether Steam is running, what's listening, whether
the `.cef-enable-remote-debugging` marker exists in each place Steam
might be installed (including the Flatpak path), whether the
port-forward service is active, and what to do about it. The usual
culprits: Steam wasn't fully restarted; the marker file is missing
(`touch ~/.steam/steam/.cef-enable-remote-debugging`, then restart); or
something else holds port 8080 — Syncthing is a known offender.

#### The manual way — Chrome DevTools

For poking at one element or trying CSS live. Needs a Chromium-based
browser; **Firefox cannot do this**.

1. `chrome://inspect` → Configure → add `localhost:8080`
2. Under "Remote Target", click **inspect** on the tab you want
3. Element-pick, or paste `SLCARS/tools/dump-classes.js` into the Console

Edits there are live but not saved.

### Which tab is which

Big Picture's tabs are **`Steam Big Picture Mode`** (main UI),
**`QuickAccess`** and **`MainMenu`**. A Steam Deck in its gamescope
session calls the main tab **`SP`** instead. `theme.json` lists both, so
the theme works either way. Toasts render inside the main window in Big
Picture, so `toasts.css` is injected there as well as into any
`notificationtoasts.*` tab.

The desktop client window (`Steam`) is deliberately not targeted.

---

## Sound

Steam's UI sounds are individually replaceable `.wav` files, and
**Audio Loader** is the supported way to replace them — it layers a pack
over Steam's own folder rather than touching it. Overwriting Steam's
files directly works until the next client update stomps them, and the
DeckThemes docs are emphatic about not doing it.

Drop audio in **`sounds/`**. `install.sh` copies it into the pack as it
deploys, so there's only ever one copy of each file in the repo.

The nine files currently in `sounds/` cover **21 of the 33** documented
Steam sounds. The other twelve sit in `pack.json`'s `ignore` list, which
leaves them at Steam's defaults — five because the docs list them as
unused, and six because nothing in the set is short enough to fit.

**[`audio/SLCARS/sfx/SOUNDS-NEEDED.md`](audio/SLCARS/sfx/SOUNDS-NEEDED.md)
has the full status** — what's assigned where, and what's still open
with a length budget for each.

The notable gap is `deck_ui_default_activation.wav`, the sound of every
button press, still on Steam's default. Nothing in the nine fits it:
`open.mp3` at 360 ms is too long to hear on every press, and reusing
`cursor-move.mp3` would make selecting sound identical to moving.

Menu music is a *separate* pack: another folder in `~/homebrew/sounds/`
with `"music": true` and a single `menu_music.mp3`.

---

## Sources

The DeckThemes docs have moved; several commonly-linked URLs now 404.
The live pages are:

- [CSS Loader — Features](https://docs.deckthemes.com/CSSLoader/Features/) — patches, dependencies, tabs, local files
- [CSS Loader — theming step by step](https://docs.deckthemes.com/CSSLoader/theming_step_by_step/)
- [CSS Loader — CEF debugger](https://docs.deckthemes.com/CSSLoader/Cef_Debugger/)
- [Audio Loader](https://docs.deckthemes.com/AudioLoader/) — pack format and the sound filename list

Current manifest versions: **9** for themes, **2** for audio packs.

On class-name translation, the mechanism the whole theme depends on:

- [DeckThemes/SDH-CssLoader](https://github.com/DeckThemes/SDH-CssLoader) — `css_inject.py` holds the rewrite rules; [releases](https://github.com/DeckThemes/SDH-CssLoader/releases/) date the feature to 2.1.0
- [api.deckthemes.com/stable.json](https://api.deckthemes.com/stable.json) — the mapping itself
- [NXE Deck](https://github.com/Zgn-Bhr/NXE-Deck), [tvOS Deck](https://github.com/zoyekerako/tvos-deck), [Always Show Game Titles](https://github.com/nkay08/deckthemes-bigpicture-always-show-game-titles) — working themes written against readable names; tvOS documents the Steam-menu mapping fault
- [beallio/steamui-watch](https://github.com/beallio/steamui-watch) — an independent build of the same mapping format

On the port discrepancy, since the official docs only mention 8081:

- [Bazzite — Steam integration](https://deepwiki.com/ublue-os/bazzite/7.2-steam-integration-and-configuration) — describes `steam-web-debug-portforward@.service` forwarding 8080 → 8081
- [decky-loader discussion #860](https://github.com/SteamDeckHomebrew/decky-loader/discussions/860) — debugger found bound to `127.0.0.1:8080`, socat used to reach it remotely
- [Bazzite on Answer Overflow](https://www.answeroverflow.com/m/1285569406394568807) — 8081 works on a Deck, refused on Bazzite
- [decky-loader issue #126](https://github.com/SteamDeckHomebrew/decky-loader/issues/126) — Syncthing taking 8080 breaks CEF debugging
- [Jovian-NixOS #460](https://github.com/Jovian-Experiments/Jovian-NixOS/issues/460) — the `.cef-enable-remote-debugging` marker file needed by hand
