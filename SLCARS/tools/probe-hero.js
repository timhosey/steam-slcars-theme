/* SLCARS — hero backdrop probe.
   Run with:  python3 tools/cef-dump.py --script tools/probe-hero.js -o slcars-hero.txt
   while the HOME screen is open. Samples Steam's recent-games backdrop
   every 250 ms for 12 s and reports its subtree, sizes, opacity,
   transforms, animations and image sources, so the Viewscreen option
   can be built against what Steam actually renders.
   Hashes are the stable.json values for gamepadhomerecentgames_* as of
   v1.2.1; if Steam updates, re-run tools/check-selectors.py --refresh. */
(async () => {
  const H = {
    Container:  "QNkOtW3xS-yj6LviWHvnd",
    Background: "_1SRoxsfD-XkekIXfr0ofs3",
    Animation:  "_3WXchKkPvnl2QloRaF5aQ7",
    Images:     "_30D-80Lg-Luy-KxOumBlaY",
    Image:      "_3Mp8R2wnoCl6ko0HAX8IHE",
    Preload:    "MYh5NAv2dEuZH1E8bRwKH",
  };
  const name = el => {
    const hits = Object.entries(H).filter(([, h]) => el.classList && el.classList.contains(h)).map(([n]) => n);
    const rest = [...(el.classList || [])].filter(c => !Object.values(H).includes(c));
    return el.tagName.toLowerCase() + (hits.length ? "[" + hits.join(",") + "]" : "") + (rest.length ? "." + rest.join(".") : "");
  };
  const info = el => {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    let s = `${name(el)}  ${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}×${Math.round(r.height)}` +
      `  pos=${cs.position} op=${cs.opacity} vis=${cs.visibility} disp=${cs.display}` +
      ` tf=${cs.transform} anim=${cs.animationName}/${cs.animationPlayState} trans=${cs.transitionProperty}:${cs.transitionDuration}` +
      ` ovf=${cs.overflow} z=${cs.zIndex}`;
    if (cs.backgroundImage !== "none") s += `  bg=${cs.backgroundImage.slice(0, 90)}`;
    if (el.tagName === "IMG") s += `  src=${(el.currentSrc || el.src).slice(0, 90)} loaded=${el.complete}/${el.naturalWidth}×${el.naturalHeight} fit=${cs.objectFit}`;
    if (el.style && el.style.cssText) s += `  inline{${el.style.cssText.slice(0, 160)}}`;
    return s;
  };
  const tree = (el, d = 0, out = []) => {
    out.push("  ".repeat(d) + info(el));
    if (d < 6) for (const c of el.children) tree(c, d + 1, out);
    return out;
  };
  const sel = Object.values(H).map(h => "." + CSS.escape(h)).join(",");
  const lines = [];
  const first = document.querySelector(sel);
  if (!first) return "✗ no backdrop element found — open the Home screen and re-run";
  const root = first.closest("." + CSS.escape(H.Container)) || first;
  lines.push("─── ANCESTORS ───");
  for (let a = root.parentElement, i = 0; a && i < 8; a = a.parentElement, i++) lines.push(info(a));
  lines.push("", "─── SUBTREE AT START ───", ...tree(root));
  lines.push("", "─── TIMELINE (every 250 ms, 12 s — move focus along the row meanwhile) ───");
  let prev = "";
  for (let t = 0; t <= 12000; t += 250) {
    const els = [...document.querySelectorAll(sel)];
    const snap = els.map(e => {
      const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      return `${name(e)} ${Math.round(r.y)}/${Math.round(r.height)} op=${(+cs.opacity).toFixed(2)} tf=${cs.transform === "none" ? "-" : cs.transform.slice(0, 40)}`;
    }).join(" | ") || "(none mounted)";
    if (snap !== prev) lines.push(`${String(t).padStart(5)}ms  ${snap}`);
    prev = snap;
    await new Promise(r => setTimeout(r, 250));
  }
  const now = document.querySelector(sel);
  lines.push("", "─── SUBTREE AT END ───", ...(now ? tree(now.closest("." + CSS.escape(H.Container)) || now) : ["(none mounted)"]));
  return lines.join("\n");
})()
