#!/usr/bin/env python3
"""SLCARS — preview the theme without a Steam machine.

Builds self-contained test pages that apply the REAL theme CSS to a DOM
skeleton matching the live Big Picture structure (from the cef dump)."""
import base64, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
THEME = os.path.join(ROOT, "SLCARS")
OUT = os.path.join(ROOT, "prototype")


def css(*rel):
    out = []
    for r in rel:
        out.append("/* ==== %s ==== */\n" % r + open(os.path.join(THEME, r), encoding="utf-8").read())
    return "\n".join(out)


def font_face():
    faces = []
    for name in ("latin", "latin-ext"):
        p = os.path.join(THEME, "fonts", "Antonio-%s.woff2" % name)
        if os.path.isfile(p):
            b64 = base64.b64encode(open(p, "rb").read()).decode()
            faces.append(
                '@font-face{font-family:"Antonio";font-weight:400 700;'
                'src:url(data:font/woff2;base64,%s) format("woff2");}' % b64)
    return "\n".join(faces)


BASE = """
html,body{margin:0;background:#000;overflow:hidden}
/* stand-ins for Steam's own base styles that our layer sits on */
.gamepadui_BasicUiRoot{position:absolute;left:0;top:0;width:1348px;height:758px;overflow:hidden}
.gamepadui_MainNavMenuMainSplit{position:static;width:1348px;height:758px;overflow:hidden}
.gamepadui_Content,.gamepadui_BasicHome{position:relative;height:100%}
.gamepadui_BasicHome{box-sizing:border-box;padding:48px 34px 18px;
  background:linear-gradient(160deg,#16324a,#0e141b 60%)}
/* backdrop: nesting and Steam-side styles as probed on the device
   (tools/probe-hero.js): Container > Images > Background(img) + Preload */
.gamepadhomerecentgames_RecentGamesBackgroundContainer{position:absolute;inset:0 0 40% 0;z-index:0}
.gamepadhomerecentgames_RecentGamesBackgroundImages{position:absolute;inset:0;z-index:0}
.gamepadhomerecentgames_RecentGamesBackground{position:absolute;left:-46px;top:-22px;width:calc(100% + 92px);height:calc(100% + 44px);overflow:hidden;opacity:.6;transform:scale(1.08);animation:stand-in-zoom 20s ease-in-out infinite alternate}
@keyframes stand-in-zoom{to{transform:scale(1.1)}}
.gamepadhomerecentgames_RecentGamesBackgroundImage{display:block;width:100%;height:100%;object-fit:cover}
.gamepadhomerecentgames_RecentGamesBackgroundImagePreload{display:none}
.header_HeaderItem{display:flex}
.header_CurrentUserAvatar{width:34px;height:34px}
.hdr{position:absolute;top:0;left:0;right:0;height:40px;z-index:6000;display:flex;align-items:center;justify-content:flex-end;gap:22px;padding-right:12px;color:#fff;font-size:18px}
.gamepadhomerecentgames_RecentGamesHeader{position:relative}
.gamepadhomerecentgames_RecentGamesHeaderLabel{font-size:22px;letter-spacing:.06em}
.row,.tabs{position:relative}
.row{display:flex;gap:14px;margin:14px 0 26px}
.appportrait_LibraryItemBox{width:150px;height:220px;background:#345}
.appportrait_LibraryItemBox.big{width:390px}
.tabs{display:flex;justify-content:center}
.gamepadtabbedpage_Tab{display:flex;align-items:center;font-size:13px;letter-spacing:.1em;padding:4px 16px}
"""

import base64 as _b64
def _svg_uri(svg):
    return "data:image/svg+xml;base64," + _b64.b64encode(svg.encode()).decode()
# a 1920×620 library-hero stand-in with features at top, middle and bottom
# so the scan is visibly travelling
HERO = _svg_uri('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="620">'
                '<defs><linearGradient id="g" x2="0" y2="1"><stop offset="0" stop-color="#1b2a4a"/>'
                '<stop offset=".5" stop-color="#7a3a6a"/><stop offset="1" stop-color="#c06a3a"/></linearGradient></defs>'
                '<rect width="1920" height="620" fill="url(#g)"/><circle cx="1180" cy="120" r="70" fill="#f2c14e"/>'
                '<rect x="300" y="290" width="1320" height="40" fill="#9be"/><path d="M0 620 L500 470 L900 560 L1400 440 L1920 620Z" fill="#221"/></svg>')
AVATAR = _svg_uri('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><rect width="64" height="64" fill="#6a8"/>'
                  '<circle cx="32" cy="26" r="13" fill="#fdb"/><rect x="12" y="44" width="40" height="20" rx="10" fill="#357"/></svg>')

SVG = '<svg width="20" height="20" viewBox="0 0 20 20"><rect x="3" y="3" width="14" height="14" rx="2"/></svg>'


def frame_page():
    style = font_face() + css("shared.css", "palettes/tng.css", "css/frame.css", "css/library.css",
                                  "options/hero-viewscreen.css") + BASE
    caps = '<div class="appportrait_LibraryItemBox big gpfocus"></div>' + \
           ''.join('<div class="appportrait_LibraryItemBox" style="background:hsl(%d,35%%,32%%)"></div>' % h
                   for h in (20, 200, 290, 120))
    tabs = ''.join('<div class="gamepadtabbedpage_Tab%s"><span class="gamepadtabbedpage_TabTitle">%s</span>'
                   '<span class="gamepadtabbedpage_TabCount" style="opacity:.5">%s</span></div>'
                   % (" gamepadtabbedpage_Selected" if i == 2 else "", t, n)
                   for i, (t, n) in enumerate([("Controller Friendly", "1202"), ("All Games", "1932"),
                                               ("Installed", "74"), ("Non-Steam", "9")]))
    body = f"""
<div class="gamepadui_SteamUIPopupWindow">
 <div class="BasicUI GamepadMode gamepadui_BasicUiRoot">
  <div class="gamepadui_MainNavMenuMainSplit">
     <div class="header_Header hdr"><div class="searchbar_SearchAndTitleContainer searchbar_ShowingSearch" style="position:relative;flex:1;height:40px;overflow:hidden;align-self:flex-start"><div class="searchbar_SearchFieldBackground" style="position:absolute;left:0;top:0;width:100%;height:45px;background:#fff;transform-origin:right"></div><svg class="searchbar_SearchIconLeft" width="18" height="18" style="position:absolute;left:10px;top:11px;transform:translateX(20px)" fill="currentColor"><circle cx="8" cy="8" r="6" stroke="currentColor" stroke-width="3" fill="none"/></svg><input class="searchbar_SearchBox searchbar_Visible" placeholder="Search for games or profiles..." style="position:relative;z-index:1;margin-left:40px;width:calc(100% - 80px);height:40px;border:0;font-size:18px;outline:none"></div><span>&#9906;</span><span>&#9993;</span><span class="header_Clock">3:33 PM</span>
       <div class="header_HeaderItem"><div class="header_CurrentUserAvatar ingame"><div><div class="header_Avatar avatarHolder ingame" style="display:flex"><div class="avatarStatus right" style="position:absolute;left:3px;top:0;width:100%;height:100%;background:rgb(89,191,64)"></div><img class="avatar" src="{AVATAR}"><div class="avatarFrame" style="position:absolute;inset:-6px;border:4px solid red"></div></div></div></div></div></div>
   <div class="gamepadui_Content"><div class="gamepadui_BasicHome gamepadui_OpaqueBackground">
     <div class="gamepadhomerecentgames_RecentGamesBackgroundContainer"><div class="gamepadhomerecentgames_RecentGamesBackgroundImages">
       <div class="gamepadhomerecentgames_RecentGamesBackground"><input style="display:none"><img class="gamepadhomerecentgames_RecentGamesBackgroundImage" src="{HERO}"></div>
       <div class="gamepadhomerecentgames_RecentGamesBackgroundImagePreload"><img src="{HERO}"></div>
     </div><div></div></div>
     <div class="gamepadhomerecentgames_RecentGamesHeader"><span class="gamepadhomerecentgames_RecentGamesHeaderLabel">Recent Games</span></div>
     <div class="row">{caps}</div>
     <div class="tabs">{tabs}</div>
   </div></div>
  </div>
 </div>
</div>"""
    return f"<!doctype html><meta charset=utf-8><title>frame test</title><style>{style}</style>{body}"


def menu_page():
    style = font_face() + css("shared.css", "palettes/tng.css", "css/mainmenu.css") + """
html,body{margin:0;background:#000;overflow:hidden}
.mainmenu_Container{position:relative;width:241px;height:759px}
.mainmenu_Menu{position:absolute;top:80px;bottom:0;left:0;right:0;display:flex;flex-direction:column;justify-content:center}
.Panel.Focusable{font-size:15px}
"""
    labels = ["Home", "Library", "Store", "Friends & Chat", "Media", "Downloads", "Settings", "Power"]
    items = []
    for i, l in enumerate(labels):
        dot = '<div class="dot" style="width:6px;height:20px;background:#fff"></div>' if i == 0 else ''
        foc = " gpfocus" if i == 2 else ""
        items.append(f'<div><div class="Panel Focusable{foc}">{dot}<div>{SVG}</div><div>{l}</div></div></div>')
    body = f'<div class="BasicUI mainmenu_Container"><div class="mainmenu_Menu">{"".join(items)}</div></div>'
    return f"<!doctype html><meta charset=utf-8><title>menu test</title><style>{style}</style>{body}"


for name, html in (("preview-frame.html", frame_page()), ("preview-menu.html", menu_page())):
    html = html.replace("/themes_custom/SLCARS/fonts/", "../SLCARS/fonts/")
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(html + "\n")
    print("wrote", name, len(html) // 1024, "KB")
print("open prototype/preview-frame.html and prototype/preview-menu.html in a browser")
