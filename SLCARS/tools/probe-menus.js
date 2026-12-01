/* SLCARS — Steam menu + Quick Access probe.
   Run with:  python3 tools/cef-dump.py --script tools/probe-menus.js -o slcars-menus.txt
   (works with the menus closed; open them first if a section is empty).
   Dumps the box model of the Steam menu's items and the QAM's tab
   column and rows: margins, padding, transforms, positions, radii, so
   the bracket and the tab rail can be fitted to what Steam lays out.
   Hashes are stable.json values as of v1.2.6. */
(() => {
  const H = {
    "mainmenu.Menu": "_23IDiI-F_FxXotrgpY71r8",
    "mainmenu.Container": "_3vzvOyI0h9mIihOEtO6wZ2",
    "qam.Menu": "_1gJzx0OgstpPqW34DFUKC6",
    "qam.Tabs": "_3Ag1wVkrYOaZyOUNWGLf3Y",
    "qam.TabsWithFooter": "_3hbAGHQ2dg-XCxrlWMbrQd",
    "qam.Tab": "_1S76C3gQf4oOTbLdTMVH0m",
    "qam.Selected": "_2QHMua1-KysYKpszTPAW_O",
    "qam.PanelOuterNav": "_2BB6uf--jFaAmdnwLOqMU7",
    "qam.AllTabContents": "_2yKG4XpAWPZeSinfRyiqk1",
    "qam.TabGroupPanel": "_1QO7bWVxsVONFdHDAJGCtF",
    "qam.TabContentColumn": "_2z5NLWXYyRbqbrFDD718Y_",
    "qam.HeaderContainer": "_3k5MHjpKaOv6C29MKPgd6x",
    "qam.Title": "_34nl5vUoFCDYYnmHNL7axB",
    "dialog.Field": "eKmEXJCm_lgme24Fp_HWt",
  };
  const hashes = Object.values(H);
  const name = el => {
    const cl = [...(el.classList || [])];
    const hits = Object.entries(H).filter(([, h]) => cl.includes(h)).map(([n]) => n);
    const rest = cl.filter(c => !hashes.includes(c)).slice(0, 4);
    return el.tagName.toLowerCase() + (hits.length ? "[" + hits.join(",") + "]" : "") + (rest.length ? "." + rest.join(".") : "");
  };
  const box = el => {
    const r = el.getBoundingClientRect(), c = getComputedStyle(el);
    let s = `${name(el)}  ${Math.round(r.x)},${Math.round(r.y)} ${Math.round(r.width)}×${Math.round(r.height)}` +
      `  pos=${c.position} disp=${c.display}${c.display.includes("flex") ? "/" + c.flexDirection + " jc=" + c.justifyContent : ""}` +
      ` m=${c.margin} p=${c.padding} ovf=${c.overflow}`;
    if (c.transform !== "none") s += ` tf=${c.transform}`;
    if (c.borderRadius !== "0px") s += ` rad=${c.borderRadius}`;
    if (c.backgroundColor !== "rgba(0, 0, 0, 0)") s += ` bg=${c.backgroundColor}`;
    if (c.opacity !== "1") s += ` op=${c.opacity}`;
    if (c.position !== "static") s += ` inset=${c.top}/${c.right}/${c.bottom}/${c.left}`;
    return s;
  };
  const tree = (el, max, d = 0, out = []) => {
    out.push("  ".repeat(d) + box(el));
    if (d < max) [...el.children].slice(0, 14).forEach(c => tree(c, max, d + 1, out));
    return out;
  };
  const q = k => document.querySelector("." + CSS.escape(H[k]));
  const out = [`viewport ${innerWidth}×${innerHeight}`];
  const mm = q("mainmenu.Menu");
  if (mm) {
    out.push("", "─── STEAM MENU: ancestors ───");
    for (let a = mm.parentElement, i = 0; a && i < 5; a = a.parentElement, i++) out.push(box(a));
    out.push("", "─── STEAM MENU: subtree ───", ...tree(mm, 4));
  }
  const qm = q("qam.Menu");
  if (qm) {
    out.push("", "─── QAM: subtree (to depth 4) ───", ...tree(qm, 4));
    const tabs = q("qam.Tabs");
    if (tabs) out.push("", "─── QAM: tab column (depth 3) ───", ...tree(tabs, 3));
    const f = q("dialog.Field");
    if (f) {
      out.push("", "─── QAM: first field row + ancestors ───");
      for (let a = f.parentElement, i = 0; a && i < 4; a = a.parentElement, i++) out.push(box(a));
      out.push(...tree(f, 4));
    }
  }
  if (!mm && !qm) return "(no Steam menu or QAM in this tab)";
  return out.join("\n");
})()
