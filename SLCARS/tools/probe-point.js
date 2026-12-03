/* SLCARS — "what's drawn here?" probe.
   Run with:  python3 tools/cef-dump.py --script tools/probe-point.js -o slcars-point.txt
   Lists every element stacked under each sample point (top first) with
   readable class names, and the box + paint of its ::before/::after —
   pseudo-elements are invisible to the other probes. Edit POINTS
   (CSS px, as in the dumps' coordinates) to aim it elsewhere.        */
(() => {
  const MAP = __SLC_MAP__;
  const POINTS = [[160, 56], [172, 42], [172, 70], [150, 56]];   // search-bar left end
  const name = el => {
    const cl = [...(el.classList || [])];
    const named = cl.map(c => MAP[c] || (/^[A-Za-z][\w-]*$/.test(c) && !/\d/.test(c) ? c : null)).filter(Boolean);
    return el.tagName.toLowerCase() + (named.length ? "." + named.join(".") : "");
  };
  const rect = el => { const r = el.getBoundingClientRect(); return `${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}×${Math.round(r.height)}`; };
  const pseudo = (el, which) => {
    const c = getComputedStyle(el, which);
    if (c.content === "none" || c.content === "normal") return null;
    return `${which} content=${c.content.slice(0, 30)} ${c.width}×${c.height} pos=${c.position} @${c.top}/${c.left} bg=${c.backgroundColor} rad=${c.borderRadius} disp=${c.display} op=${c.opacity}`;
  };
  const out = [`viewport ${innerWidth}×${innerHeight}`];
  for (const [x, y] of POINTS) {
    out.push("", `─── at ${x},${y} ───`);
    // elementsFromPoint skips pointer-events:none layers (icons,
    // decorations), so also scan every element whose box covers the point
    const hit = new Set(document.elementsFromPoint(x, y).slice(0, 12));
    for (const el of document.querySelectorAll("body *")) {
      const r = el.getBoundingClientRect();
      if (r.width && r.height && x >= r.left && x <= r.right && y >= r.top && y <= r.bottom
          && getComputedStyle(el).pointerEvents === "none") hit.add(el);
    }
    for (const el of hit) {
      const c = getComputedStyle(el);
      let s = `${name(el)}  ${rect(el)} bg=${c.backgroundColor} op=${c.opacity}`;
      if (el.tagName === "svg" || el.closest("svg")) s += ` fill=${c.fill} color=${c.color}`;
      if (c.pointerEvents === "none") s += " [pe:none]";
      if (c.borderLeftWidth !== "0px") s += ` borderL=${c.borderLeftWidth} ${c.borderLeftColor}`;
      const t = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(" ").slice(0, 40);
      if (t) s += `  "${t}"`;
      out.push(s);
      for (const w of ["::before", "::after"]) { const p = pseudo(el, w); if (p) out.push("    " + p); }
    }
  }
  return out.join("\n");
})()
