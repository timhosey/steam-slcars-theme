# Changelog

The version lives in `SLCARS/theme.json` and is bumped with every change
that ships, so CSS Loader's theme list shows which build is installed.
Patch = fixes and tweaks, minor = new surfaces or options, major =
breaking changes to patches/options.

## v1.3.5 — 2026-12-03

No change to the theme's look.

**Added**
- **Installers deploy the probe tools.** `install-local.sh` and
  `install.sh` copy `SLCARS/tools/` to `~/.local/share/slcars/tools`
  (outside the theme folder, refreshed every install) and link
  `slcars-probe` into `~/.local/bin`. `slcars-probe` lists the probes;
  `slcars-probe page` runs one and writes `slcars-page.txt`.
- `cef-dump.py` finds the class mapping in its cache, then CSS Loader's
  copy, then downloads the public table — so the name-resolving probes
  work on a machine that has never run `check-selectors.py`. Its
  "can't connect" hint points at the installed `cef-doctor.sh`.

## v1.3.4 — 2026-12-03

**Fixed**
- **Orange blob beside the search magnifier.** Steam tags the search
  text input with `searchbar_WhiteBackground` as well as the field
  behind it, so the input drew its own rounded orange end-cap next to
  the field's. The cap now applies to the field only; the input is
  always clear and borderless. Steam's 30%-white wash on the search
  container is cleared too.

**Tools**
- `probe-point.js` also lists `pointer-events: none` layers (icons,
  decorations), which `elementsFromPoint` skips, and shows left borders.

## v1.3.3 — 2026-11-30

**Fixed**
- **Home → Friends / Recommended shifted and clipped on scroll.**
  v1.3.2 pulled anything tagged `gamepadtabbedpage_Right` inside a
  docked tab row 210px left, to clear the RB/F7 glyph off the clock.
  Steam also uses that class for tab content sliding in from the right,
  so the whole page moved and was clipped. Reverted; the glyph fix
  waits for a probe of the tab header row.
- **Orange end-caps on game names** in "friends playing now" cards —
  `gamepadhomefriends_Title` is the card's game name, not a section
  heading. Caps are on `FriendsHeader` only.

**Changed**
- **Settings, LCARS pass.** Page list and content go to void; the list
  is a sidebar of plates with coloured leading caps and rounded ends,
  the current page a solid gold plate, focus a pale plate, and an
  orange bar divides list from content. Separators are mauve bars.
  Setting rows (`gamepaddialog_Field`) get the plate treatment
  everywhere, not just in the QAM.

**Tools**
- `probe-page.js` also dumps every tab header row in full.
- `check-selectors.py` accepts the literal `PageListColumn`,
  `DialogContentTransition` and `Active`.

## v1.3.2 — 2026-11-30

**Fixed**
- **RB / F7 glyph over the clock.** When a page's tab row docks into
  the header band (Home's What's New / Friends / Recommended, game
  details), the right-hand shoulder glyph landed on the clock. On the
  docked ("Floating") row it's now pulled 210px left
  (`--slc-hdr-clear`). Inferred from class names, not yet probed.

## v1.3.1 — 2026-11-30

**Fixed**
- **Home tab badges.** WHAT'S NEW's unread marker (a badge with no
  number) drew as an empty ink lozenge; empty badges are now a small
  gold-ringed dot. FRIENDS' badge kept Steam's green inner pill inside
  our ink plate; inner layers are cleared and the icon takes the digit
  colour. Bare counts ("1934") are unchanged.

**Changed**
- **Home → Friends tab.** Favourites, "friends playing now" and
  activity cards are LCARS plates (dark glass, coloured leading cap,
  rounded right end) instead of square grey boxes with a square focus
  frame; focus turns the cap gold. "View friends list" is a solid mauve
  plate. Section titles get the end-cap; activity dates are blue and
  the day rule a mauve bar.

## v1.3.0 — 2026-11-30

**Changed**
- **Downloads screen, LCARS pass.**
  - Hero: the current download's art becomes a framed panel, rounded on
    the right, on an orange base bar.
  - Graph: network bars blue, disk line gold, legend swatches matching.
  - Stats: small blue labels over gold tabular values.
  - Progress: thick rounded bars in orange on a dim track (Steam's
    blue/green gone).
  - Section headings get the end-cap plate; the hairline rule becomes a
    solid mauve bar with a rounded end.
  - Rows: dark plates with a 12px coloured leading cap — orange for the
    active download, salmon for errors, gold on focus.
  - Action buttons (download, pause) are lozenges.
  - Not yet seen on the device.

**Added**
- `tools/probe-page.js`: one probe for any screen. `cef-dump.py` now
  injects the hash → name table from the mapping cache, so the dump
  reads `downloads_SectionItem` rather than hashes.

## v1.2.6 — 2026-11-30

**Fixed**
- **Steam menu plates sat on top of the bracket spine**, so the spine
  only showed as slivers between rows, and the active row ran past the
  right edge square-ended, clipping its label. Steam offsets the item
  wrappers itself; their geometry is now reset and each plate carries
  its own 22px offset (16px spine + 6px void), with its rounded end
  enforced.

**Changed**
- **Quick Access menu, LCARS pass.**
  - The loose orange border with rounded ends down the panel's left is
    gone. The tab column is now the frame: a rail of solid, full-
    opacity blocks with elbow caps above and below that fill the
    column's spare height.
  - The selected tab is gold with its right end rounded into a pointer
    toward the panel; the focused tab goes pale.
  - Buttons (Steam's and Decky's plugin list) are lozenges with no dark
    card behind them; focus turns them gold.

**Added**
- `tools/probe-menus.js`: box model of the Steam menu and QAM, for
  fitting either if a fix misses.
- `check-selectors.py` accepts Steam's literal `DialogButton` class.

## v1.2.5 — 2026-11-30

**Fixed**
- **Tab counts unreadable, and invisible on the selected tab.** The
  count on the device is a bare `TabCount` with no badge wrapper; the
  v1.0.1 plate only targeted the wrappers, so it never drew, and its
  selected-tab rule made the digits gold on the gold tab. The ink
  lozenge now goes on whichever count element is outermost, at full
  opacity, with bright tabular digits — gold digits on the selected
  tab. The preview now uses the bare count, as Steam does.
- **Search magnifier sat on the end cap.** Icon and text moved right.

## v1.2.4 — 2026-11-30

**Fixed**
- **Search bar rendered as a clipped slab.** Steam's field background is
  45px tall inside a 40px clipping container, so the border lost its
  bottom and right edges and the square corner sat on the frame's
  curve. The field is now pinned inside the container with small
  insets and drawn as an LCARS lozenge: solid end cap on the left, dark
  glass, rounded right end. Steam's scale-in animation still runs.

## v1.2.3 — 2026-11-30

**Fixed**
- **Avatar plate now actually lands in the top arm.** The probe
  (`tools/probe-avatar.js`) showed v1.2.1's `position: fixed` resolved
  against the content well, not the screen, so the plate sat on the
  clock. It's now positioned absolutely against the header (whose box
  is known), the header is raised above the arm, and the well clips
  sideways only (`overflow-x: clip`) so the plate can sit above it.
- **Avatar showed as a green square.** Steam's online-status layer is
  a full-size coloured box behind the picture; v1.2.1 stretched it over
  the image. It's now a 3px edge on the plate's right, still in
  Steam's status colour.
- Preview mirrors the probed header and avatar markup.

The well no longer clips its top-left corner to a radius; the frame's
fillet still draws the curve.

## v1.2.2 — 2026-11-30

**Fixed**
- **Hero Art: Viewscreen rebuilt on Steam's real structure.** A live
  probe (`tools/probe-hero.js`) showed the nesting is
  `Container > Images > Background > img`, with a fresh Background
  mounted on every focus change — the reverse of what v1.2.0 assumed.
  Styling the short-lived Background as the strip is why it appeared
  late, showed black and vanished. The strip is now the always-mounted
  Container; Images is the scanning layer; each Background fills it,
  with Steam's 1.08→1.1 zoom drift switched off. Caps and sweep moved to
  the Container's pseudo-elements. Hero Art: Off and the motion switch
  follow.
- `tools/preview.py` now builds the backdrop with the probed nesting
  (and a header avatar), so the preview tests what Steam renders.

Hero Art still **defaults to Stock** until the Viewscreen is confirmed
on the device.

## v1.2.1 — 2026-11-29

**Fixed**
- **Avatar collided with the RB glyph** on game detail pages (both
  wanted the header's far-right slot). The current-user avatar now sits
  as a square plate in the right end of the top arm, cut off by void
  gaps, on every screen. Its header item moves with it, so gamepad
  focus still reaches it. Points Shop avatar frames are hidden there.
  Rail Side: Right puts it at the arm's left end; Frame Rail: No returns
  it to the header.
- **Notification toasts** ran off the right edge with an orange sliver
  poking out above and below. The colour marker was an absolutely
  positioned `::before` on a box that isn't positioned, so it sized to
  a taller ancestor. It's now the toast's left border, the box is
  `border-box`, and the toast sits inset from the screen edge.

**Changed**
- **Hero Art defaults to Stock** again. On the device the Viewscreen
  strip mostly didn't appear, and when it did it was black and vanished
  after a few seconds — Steam mounts, fades and swaps that element in
  ways the CSS didn't account for. It stays in the dropdown, marked
  experimental, until it's rebuilt from a live probe.

**Added**
- `tools/probe-hero.js` and `cef-dump.py --script`: samples the home
  backdrop's subtree, sizes, opacity and transforms over 12 seconds.

## v1.2.0 — 2026-11-29

- Viewscreen comes alive:
  - **Scan**: the strip pans slowly down through the whole key art and
    back (28s cycle, holding at each end), so the full image is seen
    over time rather than one fixed crop.
  - **Sweep**: a thin gold scan line crosses the screen every 6s.
  - Both animate transform/opacity only (GPU-composited, no per-frame
    repaint). Verified in the preview: scan travels exactly the art's
    full height and back.
- "Live Activity Bars: No" and the system reduce-motion setting now
  pause the viewscreen on a still crop ~40% down the art and drop the
  sweep. Pausing (not a forced transform) keeps this safe in every Hero
  Art mode.
- Both end caps now come from one pseudo-element, freeing the other for
  the sweep line. Caps widened to 42px so the rounded end never eats
  into the glass.

## v1.1.0 — 2026-11-29

- New **Hero Art** option (Quick Access → CSS Loader → SLCARS):
  - **Viewscreen** (default): the focused game's key art moves out from
    behind the carousel into a letterboxed LCARS viewscreen in the
    header band, with mauve end caps. The carousel sits on void. Still
    Steam's own backdrop element, so it crossfades as focus moves; its
    pan/zoom drift is held still inside the strip.
  - **Off**: no backdrop; the focused capsule carries the art.
  - **Stock**: the dimmed full-bleed backdrop from v1.0.x.
- Strip geometry measured from a 1348×758 screenshot, not yet a home
  screen dump; tunable via four variables at the top of
  `options/hero-viewscreen.css`.

## v1.0.1 — 2026-11-29

- Library and home tab pills: count badges ("ALL GAMES 1932") are now a
  dark inset plate with bold, fixed-width digits and real padding. They
  were too thin to read in condensed Antonio at Steam's default size.

## v1.0.0 — 2026-11-29

First build to render correctly on Bazzite Big Picture.

- Every selector rewritten on CSS Loader's readable-name translation,
  checked against the live DeckThemes mapping (205 live, 0 dead).
- Frame: rail, elbow, fillet and arm. Fixed an invalid gradient syntax
  that had silently stopped the frame drawing at all.
- Steam's design-system variables re-pointed at the palette.
- Steam menu rebuilt as an LCARS bracket with stencilled codes, reached
  structurally because the mapping is wrong for that module.
- Antonio enforced on every element; QAM edge clipping fixed; Points
  Shop keyboard skins overridden; search bar themed.
- Uppercase Everything now really does uppercase everything.
