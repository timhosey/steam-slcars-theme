/* SLCARS — general page probe.
   Run with:  python3 tools/cef-dump.py --script tools/probe-page.js -o slcars-page.txt
   on whatever screen needs theming. cef-dump.py replaces __SLC_MAP__
   with the hash → readable-name table from the class mapping, so the
   output reads "downloads_SectionItem" instead of "_3xYz…".
   Prints the main content area's tree (depth-limited, repeated rows
   collapsed) with box geometry, colours and radii. */
(() => {
  const MAP = __SLC_MAP__;
  const name = el => {
    const cl = [...(el.classList || [])];
    const named = cl.map(c => MAP[c] || (/^[A-Za-z][\w-]*$/.test(c) && !/\d/.test(c) ? c : null)).filter(Boolean);
    return el.tagName.toLowerCase() + (named.length ? "." + named.join(".") : "");
  };
  const box = el => {
    const r = el.getBoundingClientRect(), c = getComputedStyle(el);
    let s = `${name(el)}  ${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}×${Math.round(r.height)}`;
    if (c.position !== "static") s += ` pos=${c.position}`;
    if (c.display !== "block") s += ` disp=${c.display}`;
    if (c.backgroundColor !== "rgba(0, 0, 0, 0)") s += ` bg=${c.backgroundColor}`;
    if (c.backgroundImage !== "none") s += ` bgimg=${c.backgroundImage.slice(0, 60)}`;
    if (c.borderRadius !== "0px") s += ` rad=${c.borderRadius}`;
    if (c.boxShadow !== "none") s += ` shadow=${c.boxShadow.slice(0, 50)}`;
    if (c.opacity !== "1") s += ` op=${c.opacity}`;
    if (el.tagName === "path" || el.tagName === "line" || el.tagName === "rect") s += ` fill=${c.fill} stroke=${c.stroke}`;
    const t = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(" ").slice(0, 40);
    if (t) s += `  "${t}"`;
    return s;
  };
  const out = [];
  let maxDepth = 11;
  const walk = (el, d) => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0 && getComputedStyle(el).display === "none") return;
    out.push("  ".repeat(d) + box(el));
    if (d >= maxDepth || el.tagName === "svg") return;
    const kids = [...el.children];
    // collapse long runs of same-shaped siblings (list rows, graph bars)
    for (let i = 0; i < kids.length; i++) {
      if (i >= 3 && kids.length > 6 && name(kids[i]) === name(kids[2])) {
        const same = kids.slice(i).filter(k => name(k) === name(kids[2])).length;
        out.push("  ".repeat(d + 1) + `… ${same} more ${name(kids[2])}`);
        i += same - 1; continue;
      }
      walk(kids[i], d + 1);
    }
  };
  const root = document.querySelector('[class*="gamepadui_MainNavMenuMainSplit"]') || document.body;
  const hit = Object.entries(MAP).find(([, n]) => n === "gamepadui_MainNavMenuMainSplit");
  const split = hit ? document.querySelector("." + CSS.escape(hit[0])) : null;
  walk(split || root, 0);
  // tabbed pages sit too deep for the overview: dump each tab header
  // row (tabs, glyphs, spacers) on its own
  const named = n => Object.entries(MAP).filter(([, v]) => v === n).map(([h]) => h);
  maxDepth = 8;
  for (const h of named("gamepadtabbedpage_TabHeaderRowWrapper")) {
    for (const el of document.querySelectorAll("." + CSS.escape(h))) {
      out.push("", "─── TAB HEADER ROW ───");
      for (let a = el.parentElement, i = 0; a && i < 3; a = a.parentElement, i++) out.push("  ^ " + box(a));
      walk(el, 0);
    }
  }
  return `viewport ${innerWidth}×${innerHeight}\n` + out.join("\n");
})()
