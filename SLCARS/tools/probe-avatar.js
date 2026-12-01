/* SLCARS — header avatar probe.
   Run with:  python3 tools/cef-dump.py --script tools/probe-avatar.js -o slcars-avatar.txt
   with the Home screen open. Reports the current-user avatar's subtree
   and every ancestor up to <body>, flagging anything that captures
   position:fixed (transform, filter, will-change, contain, …) or clips
   (overflow), so the avatar can be lifted into the top arm reliably.
   Hashes are stable.json values as of v1.2.2. */
(() => {
  const H = {
    CurrentUserAvatar: "_2HXdbihGflFicz2hg8UNEV",
    Avatar:            "_7-G5YTu1gVYJpidvNYOwX",
    HeaderItem:        "_2HnVd7wV6yVaTiXfrBe3gq",
    Header:            "_1E_SL1bTibeQ3PQRBZoS_-",
    Profile:           "_1O7J00TSitZuhJeErzoVGD",
    Clock:             "_1HhLUvHH6BZLIOyOE80TVh",
    MainSplit:         "_2Y_MrEdtYx5M51OJoFSLB",
  };
  const hashes = Object.values(H);
  const name = el => {
    const cl = [...(el.classList || [])];
    const hits = Object.entries(H).filter(([, h]) => cl.includes(h)).map(([n]) => n);
    const rest = cl.filter(c => !hashes.includes(c));
    return el.tagName.toLowerCase() + (hits.length ? "[" + hits.join(",") + "]" : "") + (rest.length ? "." + rest.join(".") : "");
  };
  const rect = el => { const r = el.getBoundingClientRect(); return `${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}×${Math.round(r.height)}`; };
  const traps = cs => {
    const t = [];
    if (cs.transform !== "none") t.push("transform=" + cs.transform);
    if (cs.perspective !== "none") t.push("perspective");
    if (cs.filter !== "none") t.push("filter=" + cs.filter);
    if (cs.backdropFilter && cs.backdropFilter !== "none") t.push("backdrop-filter");
    if (cs.willChange !== "auto") t.push("will-change=" + cs.willChange);
    if (cs.contain !== "none") t.push("contain=" + cs.contain);
    if (cs.containerType && cs.containerType !== "normal") t.push("container-type=" + cs.containerType);
    return t;
  };
  const line = el => {
    const cs = getComputedStyle(el), t = traps(cs);
    let s = `${name(el)}  ${rect(el)}  pos=${cs.position} disp=${cs.display} ovf=${cs.overflow} z=${cs.zIndex}`;
    if (t.length) s += "  ⚠ FIXED-TRAP: " + t.join(" ");
    return s;
  };
  const detail = el => {
    const cs = getComputedStyle(el);
    let s = line(el) + `  pad=${cs.padding} border=${cs.borderWidth} ${cs.borderStyle} ${cs.borderColor} bg=${cs.backgroundColor}`;
    if (cs.backgroundImage !== "none") s += ` bgimg=${cs.backgroundImage.slice(0, 80)}`;
    if (el.tagName === "IMG") s += `  src=${(el.currentSrc || el.src).slice(0, 80)} loaded=${el.complete}/${el.naturalWidth}×${el.naturalHeight}`;
    if (el.getAttribute("style")) s += `  inline{${el.getAttribute("style").slice(0, 140)}}`;
    return s;
  };
  const tree = (el, d = 0, out = []) => { out.push("  ".repeat(d) + detail(el)); if (d < 7) for (const c of el.children) tree(c, d + 1, out); return out; };

  const av = document.querySelector("." + CSS.escape(H.CurrentUserAvatar)) || document.querySelector("." + CSS.escape(H.Avatar));
  if (!av) return "✗ no avatar element found — open the Home screen and re-run";
  const out = [`viewport ${innerWidth}×${innerHeight}`, "", "─── ANCESTORS (avatar → body) ───"];
  for (let a = av.parentElement; a && a !== document.documentElement; a = a.parentElement) out.push(line(a));
  out.push("", "─── AVATAR SUBTREE ───", ...tree(av));
  const hdr = av.closest("." + CSS.escape(H.Header));
  if (hdr) out.push("", "─── HEADER ROW (children) ───", ...[...hdr.querySelectorAll(":scope > *, :scope > * > *")].map(e => line(e)));
  return out.join("\n");
})()
