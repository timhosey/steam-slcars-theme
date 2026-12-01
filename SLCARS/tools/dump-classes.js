/* ─────────────────────────────────────────────────────────────────────
   SLCARS — dump Steam's real class names from the CEF debugger.

   Every selector in this theme matches a prefix like
   `gamepadtabbedpage_Tab_` because Steam appends a per-build hash. This
   prints the prefixes that actually exist in the running UI, so the
   guesswork stops.

   HOW TO RUN
     1. Decky → Settings → enable "Allow Remote CEF Debugging"
     2. Chrome → chrome://inspect → Configure → add  localhost:8081
        (you're on the same box, so localhost works)
     3. Under "Remote Target", click "inspect" on the tab you want:
          Steam Big Picture Mode   — the main UI
          QuickAccess              — the Quick Access panel
          MainMenu                 — the Steam button menu
     4. Console tab → paste this whole file → Enter
     5. It copies the report to your clipboard. Paste it back to me.

   Run it once per tab, and for the main UI run it on the screen you
   want styled — the library looks nothing like a game page in the DOM.
   ───────────────────────────────────────────────────────────────────── */

(() => {
  const classesOf = (el) => {
    const c = el.getAttribute && el.getAttribute('class');
    return typeof c === 'string' && c ? c.trim().split(/\s+/) : [];
  };

  // Older Steam builds: <module>_<Component>_<hash>. Newer builds emit
  // opaque CSS-module hashes with no readable part at all, so we sort
  // classes into three buckets and report each separately.
  const HASHED = /^([a-zA-Z0-9]+)_([A-Za-z0-9]+)_([A-Za-z0-9_-]{4,8})$/;

  // An opaque generated name: starts with _, or is a long mixed-case
  // run with no word boundary. These change every build — useless to
  // target.
  const isOpaque = (c) =>
    /^_[A-Za-z0-9_-]{8,}$/.test(c) ||
    (/^[A-Za-z0-9_-]{15,}$/.test(c) && /[a-z]/.test(c) && /[A-Z0-9]/.test(c));

  const prefixes = new Map();   // "module_Component_" -> count  (old style)
  const stable = new Map();     // hand-written, build-stable — TARGET THESE
  const opaque = new Map();     // generated hashes — do not target
  const all = document.querySelectorAll('*');

  for (const el of all) {
    for (const c of classesOf(el)) {
      const m = c.match(HASHED);
      if (m) {
        prefixes.set(`${m[1]}_${m[2]}_`, (prefixes.get(`${m[1]}_${m[2]}_`) || 0) + 1);
      } else if (isOpaque(c)) {
        opaque.set(c, (opaque.get(c) || 0) + 1);
      } else {
        stable.set(c, (stable.get(c) || 0) + 1);
      }
    }
  }

  // ── CSS custom properties ──────────────────────────────────────
  // The real prize. Steam's components read these, so overriding them
  // restyles things we have no usable selector for, and the names are
  // part of Steam's design system rather than generated per build.
  const vars = new Map();
  for (const sheet of Array.from(document.styleSheets)) {
    let rules;
    try {
      rules = sheet.cssRules;
    } catch (e) {
      continue; // cross-origin
    }
    for (const r of Array.from(rules || [])) {
      if (!r.style) continue;
      for (let i = 0; i < r.style.length; i++) {
        const p = r.style[i];
        if (p.indexOf('--') === 0 && !vars.has(p)) {
          vars.set(p, (r.style.getPropertyValue(p) || '').trim());
        }
      }
    }
  }
  // what they actually resolve to right now
  const rootStyle = getComputedStyle(document.documentElement);
  const varRows = Array.from(vars.keys())
    .sort()
    .map((k) => {
      const live = (rootStyle.getPropertyValue(k) || '').trim();
      return `  ${k.padEnd(38)} ${live || vars.get(k) || '(unset)'}`;
    });

  const bycount = (a, b) => b[1] - a[1] || a[0].localeCompare(b[0]);
  const fmt = (rows) =>
    rows.map(([k, v]) => String(v).padStart(5) + '  ' + k).join('\n');

  // ── module summary: which families exist at all ──
  // ── the outer DOM skeleton, which is what the frame hangs off ──
  const skeleton = [];
  (function walk(el, depth) {
    if (depth > 6) return;
    const cls = classesOf(el);
    const shown = cls.length ? '.' + cls.join('.') : '';
    const box = el.getBoundingClientRect();
    const size =
      box.width && box.height
        ? `  [${Math.round(box.width)}x${Math.round(box.height)}]`
        : '';
    skeleton.push('  '.repeat(depth) + el.tagName.toLowerCase() + shown + size);
    const kids = Array.from(el.children);
    // only follow children big enough to be structural
    for (const k of kids.slice(0, 6)) walk(k, depth + 1);
    if (kids.length > 6) {
      skeleton.push('  '.repeat(depth + 1) + `… ${kids.length - 6} more`);
    }
  })(document.body, 0);

  // ── full-viewport elements: the frame's best anchor ──
  // Report ALL of them, whatever their classes look like, and flag the
  // stable classes on each — those are what a frame selector can use.
  const vw = window.innerWidth,
    vh = window.innerHeight;
  const fullscreen = [];
  for (const el of all) {
    const b = el.getBoundingClientRect();
    if (b.width >= vw * 0.95 && b.height >= vh * 0.9) {
      const cls = classesOf(el);
      const good = cls.filter((c) => !isOpaque(c));
      const cs = getComputedStyle(el);
      fullscreen.push(
        `  ${el.tagName.toLowerCase()}${cls.length ? '.' + cls.join('.') : ''}\n` +
          `      [${Math.round(b.width)}x${Math.round(b.height)}] ` +
          `pos=${cs.position} overflow=${cs.overflow} bg=${cs.backgroundColor}\n` +
          `      stable: ${good.length ? good.join(' ') : '(none — only hashes)'}`
      );
    }
  }

  const report = [
    '═══ SLCARS class dump ═══',
    `url      : ${location.href.slice(0, 120)}`,
    `title    : ${document.title}`,
    `viewport : ${vw}x${vh}`,
    `elements : ${all.length}`,
    `classes  : ${stable.size} stable, ${opaque.size} opaque, ` +
      `${prefixes.size} old-style module prefixes`,
    '',
    '─── CSS CUSTOM PROPERTIES ───',
    '    Overriding these is build-proof; selectors on hashed classes',
    '    are not. This is the primary surface to theme against.',
    '',
    varRows.length ? varRows.join('\n') : '  (none readable)',
    '',
    '─── STABLE CLASSES (hand-written — safe to target) ───',
    fmt([...stable].sort(bycount)),
    '',
    '─── FULL-VIEWPORT ELEMENTS (frame anchors) ───',
    fullscreen.length ? fullscreen.join('\n\n') : '  (none found)',
    '',
    '─── DOM SKELETON ───',
    skeleton.join('\n'),
    '',
    '─── OLD-STYLE MODULE PREFIXES (if any) ───',
    prefixes.size ? fmt([...prefixes].sort(bycount)) : '  (none — this build uses opaque hashes)',
    '',
    '─── OPAQUE HASHES (change every build — do NOT target) ───',
    fmt([...opaque].sort(bycount).slice(0, 25)),
    `  … ${Math.max(0, opaque.size - 25)} more`,
  ].join('\n');

  console.log(report);

  try {
    copy(report); // DevTools console helper; absent outside DevTools
    console.log('%c✓ copied to clipboard', 'color:#ffcc66;font-weight:bold');
  } catch (e) {
    console.log('(select the output above and copy it manually)');
  }

  // Returned as well as logged, so cef-dump.py can collect it over the
  // debugger protocol without anyone opening DevTools.
  return report;
})();
