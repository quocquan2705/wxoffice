#!/usr/bin/env python3
"""Deep-brand ONLYOFFICE Desktop Editors into WXOffice:
- Microsoft 365 / Windows 11 Fluent Light UI for BOTH Start Screen AND Word/Excel/PowerPoint Editors
- Floating rounded Fluent Ribbon cards, soft shadows, clean typography, crisp contrast
- Removes AI Chat, AI Tools, Cloud panels, and Auto-Update prompts
- Replaces About dialog, locale strings, logos, high-DPI tab PNGs, and Taskbar title
"""
import argparse
import base64
import json
import pathlib
import re
import shutil
import struct
import zlib


def find_app_root(stage_dir: pathlib.Path) -> pathlib.Path:
    if (stage_dir / "DesktopEditors.exe").exists():
        return stage_dir
    for exe in stage_dir.rglob("DesktopEditors.exe"):
        return exe.parent
    raise FileNotFoundError(f"DesktopEditors.exe not found under {stage_dir}")


def replace_brand_text(val: str, brand: str, author: str, contact: str) -> str:
    val = val.replace("ONLYOFFICE Desktop Editors", brand)
    val = val.replace("ONLYOFFICE Docs", brand)
    val = val.replace("ONLYOFFICE", brand)
    val = val.replace("Ascensio System SIA", contact)
    return val


def walk_json_values(obj, brand: str, author: str, contact: str):
    if isinstance(obj, str):
        return replace_brand_text(obj, brand, author, contact)
    if isinstance(obj, list):
        return [walk_json_values(x, brand, author, contact) for x in obj]
    if isinstance(obj, dict):
        return {k: walk_json_values(v, brand, author, contact) for k, v in obj.items()}
    return obj


def build_ui_injection(brand: str, author: str, contact: str, logo_b64: str) -> str:
    logo_data_uri = f"data:image/png;base64,{logo_b64}" if logo_b64 else ""
    return f"""
<!-- WXOffice Microsoft 365 / Windows 11 Fluent Light Theme -->
<style id="wxoffice-custom-theme">
  /* 1. Crisp Microsoft Office 365 / Windows 11 Fluent Light Palette (High-Contrast & Realistic) */
  :root,
  body,
  [data-theme-id="theme-light"],
  [data-theme-id="theme-classic-light"],
  [data-theme-id="theme-system"] {{
    --background-normal: #e8edf4 !important;
    --background-normal-element: #ffffff !important;
    --background-normal-element-light: #ffffff !important;
    --background-tabbar: #e2e8f0 !important;
    --background-action-panel: #ffffff !important;
    --background-button: #ffffff !important;
    --background-icon-normal: #edf2f7 !important;
    --background-accent-button: #185abd !important;
    --background-primary-button: #185abd !important;
    --background-primary-dialog-button: #185abd !important;
    --background-toolbar: #ffffff !important;
    --background-toolbar-additional: #f8fafc !important;
    --background-toolbar-tab: #eef2f7 !important;
    --background-pane: #f8fafc !important;
    --background-pane-additional: #ffffff !important;
    --background-statusbar: #eef2f7 !important;
    --background-scroll-thumb: #94a3b8 !important;
    --border-color: #cbd5e1 !important;
    --border-divider: #cbd5e1 !important;
    --border-sidebar: #cbd5e1 !important;
    --border-tabbar: #cbd5e1 !important;
    --border-regular-control: #94a3b8 !important;
    --border-control-focus: #185abd !important;
    --text-normal: #111827 !important;
    --text-secondary: #374151 !important;
    --text-tertiary: #4b5563 !important;
    --text-link: #185abd !important;
    --icon-normal: #1f2937 !important;
    --icon-blue: #185abd !important;
    --border-radius-list-files-item: 10px !important;
    --border-radius-sidebar-item: 8px !important;
    --border-radius-sidebar-item-icon: 8px !important;
  }}

  body {{
    font-family: "Segoe UI Variable", "Segoe UI", system-ui, -apple-system, sans-serif !important;
    -webkit-font-smoothing: subpixel-antialiased;
    text-rendering: optimizeLegibility;
  }}

  /* 2. Crisp Microsoft 365 Floating Ribbon & Sharp Icon/Button Depth */
  .toolbar {{
    background: #eef2f7 !important;
    border-bottom: 1px solid #cbd5e1 !important;
  }}
  .toolbar .box-tabs {{
    background: #eef2f7 !important;
    padding-left: 8px !important;
  }}
  .toolbar .box-panels {{
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
    margin: 0 8px 3px 8px !important;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08), inset 0 1px 0 #ffffff !important;
  }}
  .ribtab {{
    border-radius: 6px 6px 0 0 !important;
    font-weight: 600 !important;
    color: #374151 !important;
    border-bottom: 2.5px solid transparent !important;
    transition: background 0.12s ease, color 0.12s ease, border-color 0.12s ease !important;
  }}
  .ribtab:hover {{
    background: rgba(255, 255, 255, 0.7) !important;
    color: #111827 !important;
  }}
  .ribtab.active {{
    background: #ffffff !important;
    color: var(--wx-accent, #185abd) !important;
    border-bottom-color: var(--wx-accent, #185abd) !important;
  }}
  .btn-toolbar,
  .toolbar button {{
    border-radius: 5px !important;
    color: #111827 !important;
    transition: background 0.1s ease, box-shadow 0.1s ease !important;
  }}
  .toolbar__icon,
  .toolbar__icon-big {{
    filter: contrast(1.12) saturate(1.08);
  }}
  .btn-toolbar:hover,
  .toolbar button:hover {{
    background: color-mix(in srgb, var(--wx-accent, #185abd) 12%, #ffffff) !important;
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--wx-accent, #185abd) 28%, transparent) !important;
  }}
  .btn-toolbar.active,
  .btn-toolbar.pressed {{
    background: color-mix(in srgb, var(--wx-accent, #185abd) 18%, #ffffff) !important;
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--wx-accent, #185abd) 45%, transparent) !important;
  }}
  .statusbar {{
    background: #eef2f7 !important;
    border-top: 1px solid #cbd5e1 !important;
    color: #374151 !important;
    font-weight: 500 !important;
  }}

  /* 3. Modern Fluent Start Screen Cards & Elevation */
  [class*="card"],
  [class*="template-item"],
  [class*="create-item"] {{
    border-radius: 12px !important;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease !important;
  }}
  [class*="card"]:hover,
  [class*="create-item"]:hover {{
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08) !important;
    border-color: #93c5fd !important;
  }}

  /* 4. Remove AI Chat, AI Tools, Clouds, Promos & Auto-Update clutter */
  a[href="/aichat"],
  a[href="/aitools"],
  a[href="/clouds"],
  a[href*="/aichat"],
  a[href*="/aitools"],
  a[href*="/clouds"],
  a[href*="onlyoffice.com"],
  a[href*="docspace"],
  [data-id="cloud"],
  [data-id="connect-cloud"],
  #btn-connect-cloud,
  #panel-clouds,
  .cloud-providers,
  .promo-banner,
  .banner-promo,
  .update-status-row,
  .update-action-row,
  .about-links {{ display: none !important; }}

  *:has(> svg > use[href="#aichat"]),
  *:has(> svg > use[href="#aichat20"]),
  *:has(> svg > use[href="#aitools"]),
  *:has(> svg > use[href="#cloud"]) {{ display: none !important; }}
</style>
<script id="wxoffice-custom-script">
(function () {{
  var BRAND = {json.dumps(brand)};
  var AUTHOR = {json.dumps(author)};
  var CONTACT = {json.dumps(contact)};
  var LOGO_URI = {json.dumps(logo_data_uri)};

  function applyAppAccent() {{
    var href = location.href.toLowerCase();
    var accent = "#185abd"; // Word blue default
    if (href.indexOf("spreadsheeteditor") !== -1) accent = "#107c41"; // Excel green
    else if (href.indexOf("presentationeditor") !== -1) accent = "#c43e1c"; // PowerPoint orange-red
    else if (href.indexOf("pdfeditor") !== -1) accent = "#d13438"; // PDF red
    document.documentElement.style.setProperty("--wx-accent", accent);
    document.documentElement.style.setProperty("--background-accent-button", accent);
    document.documentElement.style.setProperty("--border-control-focus", accent);
    document.documentElement.style.setProperty("--text-link", accent);
  }}

  function patchDom() {{
    applyAppAccent();
    document.querySelectorAll('a, button, [role="menuitem"]').forEach(function (el) {{
      var txt = (el.textContent || "").trim();
      if (/^(Trò chuyện AI|AI Chat|AI Tools|Đám mây|Clouds|Kết nối với đám mây)$/i.test(txt)) {{
        el.style.setProperty("display", "none", "important");
      }}
    }});

    document.querySelectorAll(".about-appname").forEach(function (el) {{
      if (el.textContent !== BRAND) el.textContent = BRAND;
    }});
    document.querySelectorAll(".about-edition-label").forEach(function (el) {{
      if (el.textContent.indexOf(BRAND) === -1) el.textContent = "Phiên bản cá nhân " + BRAND;
    }});
    document.querySelectorAll(".about-copyright").forEach(function (el) {{
      var want = "Liên hệ tác giả: " + CONTACT;
      if (el.textContent.trim() !== want) el.textContent = want;
    }});
    document.querySelectorAll(".about-appinfo").forEach(function (box) {{
      box.querySelectorAll("p, div, span").forEach(function (node) {{
        if (node.children.length === 0 && /ONLYOFFICE|Ascensio/i.test(node.textContent || "")) {{
          node.textContent = node.textContent
            .replace(/ONLYOFFICE Desktop Editors/gi, BRAND)
            .replace(/ONLYOFFICE/gi, BRAND)
            .replace(/Ascensio System SIA/gi, CONTACT);
        }}
      }});
    }});

    if (LOGO_URI) {{
      document.querySelectorAll("svg.ver-logo").forEach(function (svg) {{
        if (svg.dataset.wxPatched) return;
        svg.dataset.wxPatched = "1";
        var img = document.createElement("img");
        img.src = LOGO_URI;
        img.alt = BRAND;
        img.style.cssText = "width:48px;height:48px;object-fit:contain;display:block;";
        svg.replaceWith(img);
      }});
    }}
  }}

  document.addEventListener("DOMContentLoaded", function () {{
    patchDom();
    if (document.body) {{
      new MutationObserver(patchDom).observe(document.body, {{ childList: true, subtree: true }});
    }}
  }});
}})();
</script>
"""


_FONT5X7 = {
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "C": ["01110","10001","10000","10000","10000","10001","01110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


def make_compact_wx_png(w: int, h: int, target_len: int) -> bytes | None:
    """Create a crisp 4-color transparent indexed PNG ('WXOFFICE': blue W, pink X, rich slate OFFICE)
    clearly readable on Light Fluent titlebar (and still visible on gray/dark bars)."""
    # Palette: 0=transparent, 1=deep royal blue W (#1D4ED8), 2=deep magenta pink X (#DB2777), 3=crisp slate-blue OFFICE (#334155)
    plte = bytes([0, 0, 0, 29, 78, 216, 219, 39, 119, 51, 65, 85])
    trns = bytes([0, 255, 255, 255])

    grid = [bytearray(w) for _ in range(h)]
    text = "WXOFFICE"
    scale = max(1, min(w // 52, h // 10))
    char_w = 5 * scale
    gap = max(1, scale)
    total_w = len(text) * char_w + (len(text) - 1) * gap
    start_x = max(1, (w - total_w) // 2)
    start_y = max(1, (h - 7 * scale) // 2)

    for idx, ch in enumerate(text):
        glyph = _FONT5X7.get(ch, _FONT5X7[" "])
        col_idx = 1 if idx == 0 else (2 if idx == 1 else 3)
        ox = start_x + idx * (char_w + gap)
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            py, px = start_y + gy * scale + dy, ox + gx * scale + dx
                            if 0 <= py < h and 0 <= px < w:
                                grid[py][px] = col_idx

    raw = b"".join(b"\x00" + bytes(r) for r in grid)

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0))
    plte_c = chunk(b"PLTE", plte)
    trns_c = chunk(b"tRNS", trns)
    idat = chunk(b"IDAT", zlib.compress(raw, 9))
    iend = chunk(b"IEND", b"")
    base_png = b"\x89PNG\r\n\x1a\n" + ihdr + plte_c + trns_c + idat + iend

    if len(base_png) > target_len:
        return None
    if len(base_png) == target_len:
        return base_png
    pad_needed = target_len - len(base_png)
    if pad_needed >= 15:
        txt_chunk = chunk(b"tEXt", b"wx\x00" + b" " * (pad_needed - 15))
        return base_png[:-12] + txt_chunk + iend
    return base_png + b"\x00" * pad_needed


def patch_qt_zlib_app_ico(data: bytearray, ico_path: pathlib.Path) -> int:
    """Replace the Qt rcc zlib-compressed app.ico inside editors.exe at the root (zero Taskbar flash)."""
    if not ico_path.exists():
        return 0
    full_ico = ico_path.read_bytes()
    # Extract smaller sizes (<=64px) from multi-size ICO if full ICO compresses larger than slot
    def extract_sub_ico(ico_bytes: bytes, max_dim: int) -> bytes:
        cnt = struct.unpack_from("<H", ico_bytes, 4)[0]
        kept = []
        for idx in range(cnt):
            o = 6 + idx * 16
            w, h = ico_bytes[o], ico_bytes[o + 1]
            dim = 256 if w == 0 else w
            if dim <= max_dim:
                sz, img_off = struct.unpack_from("<II", ico_bytes, o + 8)
                kept.append((ico_bytes[o:o + 8], ico_bytes[img_off:img_off + sz]))
        if not kept:
            return ico_bytes
        out = bytearray(struct.pack("<HHH", 0, 1, len(kept)))
        off = 6 + 16 * len(kept)
        for hdr8, img in kept:
            out += hdr8 + struct.pack("<II", len(img), off)
            off += len(img)
        for _, img in kept:
            out += img
        return bytes(out)

    patched = 0
    for hdr in (b"\x78\x9c", b"\x78\xda"):
        pos = 0
        while True:
            i = data.find(hdr, pos)
            if i == -1 or i < 8:
                break
            entry_len, uncomp_len = struct.unpack_from(">II", data, i - 8)
            if 1000 < entry_len < 200000 and 1000 < uncomp_len < 500000 and i + entry_len - 4 <= len(data):
                try:
                    dobj = zlib.decompressobj()
                    dec = dobj.decompress(bytes(data[i:i + entry_len - 4]))
                    if len(dec) == uncomp_len and dec.startswith(b"\x00\x00\x01\x00"):
                        slot = entry_len - 4
                        cand = full_ico
                        comp = zlib.compress(cand, 9)
                        if len(comp) > slot:
                            cand = extract_sub_ico(full_ico, 48)
                            comp = zlib.compress(cand, 9)
                        if len(comp) <= slot:
                            data[i - 4:i] = struct.pack(">I", len(cand))
                            data[i:i + slot] = comp + b"\x00" * (slot - len(comp))
                            patched += 1
                            pos = i + slot
                            continue
                except Exception:
                    pass
            pos = i + 2
    return patched


def patch_editors_exe_logos(app_root: pathlib.Path, brand: str, ico_path: pathlib.Path | None = None) -> int:
    exe = app_root / "editors.exe"
    if not exe.exists():
        return 0
    data = bytearray(exe.read_bytes())
    patched = 0
    if ico_path:
        patched += patch_qt_zlib_app_ico(data, ico_path)

    for m in re.finditer(rb'<svg[^>]{0,160}viewBox="0 0 85 20"[^>]*>.*?</svg>', data, re.DOTALL):
        orig = m.group(0)
        is_dark = b'fill="#fff"' in orig or b'fill="#FFF"' in orig
        text_fill = "#F8FAFC" if is_dark else "#1E293B"
        suffix = brand[2:] if brand.upper().startswith("WX") else brand
        new_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="85" height="20" viewBox="0 0 85 20">'
            f'<text x="2" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="14" font-weight="900" fill="#1D4ED8">W</text>'
            f'<text x="16" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="14" font-weight="900" fill="#DB2777">X</text>'
            f'<text x="27" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="13.5" font-weight="700" fill="{text_fill}">{suffix}</text>'
            f'</svg>'
        ).encode("utf-8")
        if len(new_svg) <= len(orig):
            pad = len(orig) - len(new_svg)
            data[m.start():m.end()] = new_svg[:-6] + (b" " * pad) + b"</svg>"
            patched += 1

    tab_dims = {(85, 20), (106, 25), (128, 30), (149, 35)}
    sig = b"\x89PNG\r\n\x1a\n"
    pos = 0
    while True:
        i = data.find(sig, pos)
        if i == -1:
            break
        w, h = struct.unpack(">II", data[i + 16:i + 24])
        iend = data.find(b"IEND", i)
        if iend != -1 and (w, h) in tab_dims:
            end = iend + 8
            orig_len = end - i
            repl = make_compact_wx_png(w, h, target_len=orig_len)
            if repl and len(repl) == orig_len:
                data[i:end] = repl
                patched += 1
        pos = i + 8

    win_needle = b"\x00\x00" + "ONLYOFFICE".encode("utf-16le") + b"\x00\x00"
    repl_title = brand[:10].encode("utf-16le")
    repl_padded = b"\x00\x00" + repl_title + b"\x00" * (20 - len(repl_title)) + b"\x00\x00"
    pos = 0
    while True:
        i = data.find(win_needle, pos)
        if i == -1:
            break
        ctx = data[max(0, i - 24):i + 48]
        if b"S\x00O\x00F\x00T\x00W\x00A\x00R\x00E\x00" not in ctx and b"ProductName" not in ctx:
            data[i:i + len(win_needle)] = repl_padded
            patched += 1
        pos = i + 2

    for ascii_needle, prefix, suffix in [
        (b"ONLYOFFICE\x00\x00ver.", b"", b"\x00\x00ver."),
        (b"DesktopEditors\x00\x00ONLYOFFICE\x00", b"DesktopEditors\x00\x00", b"\x00"),
    ]:
        ascii_brand = brand.encode("ascii", "ignore")[:10]
        ascii_repl = prefix + ascii_brand + b"\x00" * (10 - len(ascii_brand)) + suffix
        i = data.find(ascii_needle)
        if i != -1:
            data[i:i + len(ascii_needle)] = ascii_repl
            patched += 1

    if patched:
        exe.write_bytes(data)
    return patched


def brand_portable(stage_dir: pathlib.Path, brand: str, author: str, contact: str, branding_dir: pathlib.Path) -> pathlib.Path:
    app_root = find_app_root(stage_dir)
    json_patched = 0
    html_patched = 0
    logo_patched = 0
    logo_png = branding_dir / "wxoffice-logo.png"
    logo_svg = branding_dir / "wxoffice-logo.svg"
    logo_ico = branding_dir / "wxoffice.ico"
    exe_svg_patched = patch_editors_exe_logos(app_root, brand, logo_ico)
    logo_b64 = base64.b64encode(logo_png.read_bytes()).decode("ascii") if logo_png.exists() else ""
    injection = build_ui_injection(brand, author, contact, logo_b64)

    if logo_ico.exists():
        for ico_name in ("app.ico", "wxoffice.ico"):
            target_ico = app_root / ico_name
            if ico_name == "wxoffice.ico" or target_ico.exists():
                shutil.copyfile(logo_ico, target_ico)

    for f in app_root.rglob("*.json"):
        low_parts = [p.lower() for p in f.parts]
        is_locale = any(k in low_parts for k in ("locale", "locales", "translations", "lang", "langs"))
        if not is_locale and f.name.lower() not in ("manifest.json", "config.json"):
            continue
        try:
            raw = f.read_text(encoding="utf-8")
            if "ONLYOFFICE" not in raw and "Ascensio" not in raw:
                continue
            data = json.loads(raw)
        except Exception:
            continue
        updated_data = walk_json_values(data, brand, author, contact)
        f.write_text(json.dumps(updated_data, ensure_ascii=False), encoding="utf-8")
        json_patched += 1

    for f in app_root.rglob("*.html"):
        try:
            raw = f.read_text(encoding="utf-8")
        except Exception:
            continue
        updated = re.sub(
            r"<!-- WXOffice.*?-->\s*<style id=\"wxoffice-custom-theme\">.*?</style>\s*<script[^>]*>.*?</script>",
            "",
            raw,
            flags=re.DOTALL,
        )
        updated = re.sub(r"<title>[^<]*ONLYOFFICE[^<]*</title>", f"<title>{brand}</title>", updated, flags=re.IGNORECASE)
        updated = updated.replace("ONLYOFFICE Desktop Editors", brand)
        updated = updated.replace("Ascensio System SIA", contact)
        if "</head>" in updated.lower():
            updated = re.sub(r"</head>", lambda _: injection + "\n</head>", updated, count=1, flags=re.IGNORECASE)
        if updated != raw:
            f.write_text(updated, encoding="utf-8")
            html_patched += 1

    skip_words = ("cloud", "nextcloud", "owncloud", "seafile", "dropbox", "google", "box", "moodle", "kdrive", "zotero", "mendeley")
    if logo_svg.exists():
        for f in app_root.rglob("*.svg"):
            n = f.name.lower()
            if "logo" in n and not any(w in n for w in skip_words):
                try:
                    shutil.copyfile(logo_svg, f)
                    logo_patched += 1
                except Exception:
                    pass
    if logo_png.exists():
        for f in app_root.rglob("*.png"):
            n = f.name.lower()
            if "logo" in n and not any(w in n for w in skip_words):
                try:
                    shutil.copyfile(logo_png, f)
                    logo_patched += 1
                except Exception:
                    pass

    # Bundle exclusive WX Tools & WX Giáo Viên plugins under their exact {GUID} folders
    builder_root = branding_dir.parent
    plugins_dir = app_root / "editors" / "sdkjs-plugins"
    if plugins_dir.exists():
        for rm_name in ("wx-tools", "{9DC93CDB-B576-4F0C-B55E-FCC9C48DD007}"):
            rm_path = plugins_dir / rm_name
            if rm_path.exists():
                shutil.rmtree(rm_path)
        for src_name, guid_dir in [
            ("wx-tools", "{9F8A7B6C-5D4E-4F3A-8B2C-20260000WX01}"),
            ("wx-teacher", "{9F8A7B6C-5D4E-4F3A-8B2C-20260000WX02}"),
        ]:
            src_p = builder_root / "plugins" / src_name
            if src_p.exists():
                dst_p = plugins_dir / guid_dir
                if dst_p.exists():
                    shutil.rmtree(dst_p)
                shutil.copytree(src_p, dst_p)

    # Rebrand Plugin Manager ({AA2EA9B6-9EC2-415F-9762-634EE8D9A95E}) display strings ("By ONLYOFFICE" -> "By WXOffice")
    pm_store = plugins_dir / "{AA2EA9B6-9EC2-415F-9762-634EE8D9A95E}" / "store"
    if pm_store.exists():
        for pf in (*pm_store.rglob("*.js"), *pm_store.rglob("*.json"), *pm_store.rglob("*.html")):
            try:
                raw = pf.read_text(encoding="utf-8")
            except Exception:
                continue
            upd = raw.replace("By ONLYOFFICE", f"By {brand}").replace("by ONLYOFFICE", f"by {brand}")
            if pf.suffix == ".json":
                upd = upd.replace("ONLYOFFICE", brand).replace("Ascensio System SIA", contact)
            if upd != raw:
                pf.write_text(upd, encoding="utf-8")

    tpl_src = builder_root / "templates"
    if tpl_src.exists():
        tpl_dst = app_root / "templates"
        if tpl_dst.exists():
            shutil.rmtree(tpl_dst)
        shutil.copytree(tpl_src, tpl_dst)

    print(
        f"Deep-branded {app_root} -> '{brand}' / '{contact}': "
        f"{json_patched} JSON locales, {html_patched} HTML, {logo_patched} logos, {exe_svg_patched} EXE resources updated (+ WX Tools & VN Templates)."
    )
    return app_root


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--author", required=True)
    p.add_argument("--contact", default="QuoccQuann • Zalo: 0773028365")
    p.add_argument("--branding-dir", default="builder/branding")
    p.add_argument("--out-path-file", default="")
    args = p.parse_args()

    app_root = brand_portable(
        pathlib.Path(args.stage),
        args.brand,
        args.author,
        args.contact,
        pathlib.Path(args.branding_dir),
    )
    if args.out_path_file:
        pathlib.Path(args.out_path_file).write_text(str(app_root.resolve()), encoding="utf-8")


if __name__ == "__main__":
    main()
