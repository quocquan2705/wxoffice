#!/usr/bin/env python3
"""Deep-brand ONLYOFFICE Desktop Editors portable package to WXOffice:
- Unified Midnight Slate + Blue/Pink Dark Mode theme matching the 3D WX logo
- Removes AI Chat, AI Tools, Cloud panels, and Update button
- Replaces About dialog (name, copyright, 3D WX logo) dynamically via MutationObserver
- Replaces locale strings, SVG/PNG logos, and root app.ico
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
<!-- WXOffice Unified Modern Dark Theme, No AI/Cloud, Custom About & Contact -->
<style id="wxoffice-custom-theme">
  /* 1. Unified WXOffice Midnight Slate + Electric Blue / Rose Pink palette */
  :root,
  body,
  [data-theme-id="theme-dark"],
  [data-theme-id="theme-contrast-dark"],
  [data-theme-id="theme-classic-light"],
  [data-theme-id="theme-light"] {{
    --background-normal: #0f172a !important;
    --background-normal-element: #162033 !important;
    --background-normal-element-light: #1e293b !important;
    --background-tabbar: #0b1120 !important;
    --background-action-panel: #162033 !important;
    --background-button: #1e293b !important;
    --background-icon-normal: #1e293b !important;
    --background-accent-button: #2563eb !important;
    --background-primary-button: #2563eb !important;
    --background-scroll-thumb: #334155 !important;
    --border-color: #293548 !important;
    --border-divider: #243044 !important;
    --border-sidebar: #1e293b !important;
    --border-tabbar: #1e293b !important;
    --border-regular-control: #334155 !important;
    --border-control-focus: #ec4899 !important;
    --text-normal: #f1f5f9 !important;
    --text-secondary: #94a3b8 !important;
    --text-tertiary: #64748b !important;
    --text-link: #60a5fa !important;
    --icon-normal: #cbd5e1 !important;
    --icon-blue: #38bdf8 !important;
  }}

  /* 2. Remove AI Chat, AI Tools, Clouds, Promos & Auto-Update button */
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

  /* Hide menu items that contain AI Chat icon */
  *:has(> svg > use[href="#aichat"]),
  *:has(> svg > use[href="#aichat20"]),
  *:has(> svg > use[href="#aitools"]),
  *:has(> svg > use[href="#cloud"]) {{ display: none !important; }}

  /* 3. Unified Accent Buttons & Active States */
  button.primary,
  .btn-primary {{
    background: linear-gradient(135deg, #2563eb, #db2777) !important;
    border: none !important;
    color: #ffffff !important;
  }}

  /* 4. Sleek Author Contact Pill (matches Midnight Slate + Blue/Pink theme) */
  .wxoffice-contact-badge {{
    position: fixed;
    right: 16px;
    bottom: 12px;
    z-index: 99999;
    padding: 6px 14px;
    border-radius: 999px;
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 12px;
    font-weight: 600;
    color: #e2e8f0;
    background: rgba(22, 32, 51, 0.94);
    border: 1px solid rgba(56, 189, 248, 0.35);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
    pointer-events: none;
  }}
  .wxoffice-contact-badge b {{
    background: linear-gradient(90deg, #60a5fa, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
</style>
<script id="wxoffice-custom-script">
(function () {{
  var BRAND = {json.dumps(brand)};
  var AUTHOR = {json.dumps(author)};
  var CONTACT = {json.dumps(contact)};
  var LOGO_URI = {json.dumps(logo_data_uri)};

  function patchDom() {{
    // Hide AI & Cloud nav items even if router uses hash/dynamic href
    document.querySelectorAll('a, button, [role="menuitem"]').forEach(function (el) {{
      var txt = (el.textContent || "").trim();
      if (/^(Trò chuyện AI|AI Chat|AI Tools|Đám mây|Clouds|Kết nối với đám mây)$/i.test(txt)) {{
        el.style.setProperty("display", "none", "important");
      }}
    }});

    // Patch About Dialog dynamically
    document.querySelectorAll(".about-appname").forEach(function (el) {{
      if (el.textContent !== BRAND) el.textContent = BRAND;
    }});
    document.querySelectorAll(".about-edition-label").forEach(function (el) {{
      if (el.textContent.indexOf(BRAND) === -1) el.textContent = "Phiên bản cá nhân " + BRAND;
    }});
    document.querySelectorAll(".about-copyright").forEach(function (el) {{
      var want = "© 2026 " + CONTACT + ". All rights reserved.";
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

    // Replace About 3-layer SVG logo with approved 3D WX transparent logo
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

    // Add sleek contact badge on Start Screen only (not inside editor iframes)
    if (!document.getElementById("wxoffice-contact-badge") && document.body) {{
      var isEditor = /documenteditor|spreadsheeteditor|presentationeditor|pdfeditor/i.test(location.href);
      if (!isEditor) {{
        var badge = document.createElement("div");
        badge.id = "wxoffice-contact-badge";
        badge.className = "wxoffice-contact-badge";
        badge.innerHTML = "<b>" + BRAND + "</b> &nbsp;•&nbsp; Liên hệ tác giả: " + CONTACT;
        document.body.appendChild(badge);
      }}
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


# Tiny 5x7 crisp bitmap font for generating ultra-compact (<450B) indexed PNGs matching exact Qt resource sizes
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


def make_compact_wx_png(w: int, h: int, dark_bg: bool, target_len: int) -> bytes | None:
    """Create a crisp 4-color transparent indexed PNG ('WXOFFICE' with blue W, pink X) padded to target_len."""
    # Palette: 0=transparent, 1=blue W (#3B82F6), 2=pink X (#EC4899), 3=crisp high-contrast text
    # Use #38BDF8 (sky blue) or #94A3B8 / #F8FAFC so it stays readable on BOTH dark and light bars
    txt_rgb = (248, 250, 252) if dark_bg else (30, 41, 59)
    plte = bytes([0, 0, 0, 59, 130, 246, 236, 72, 153, *txt_rgb])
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
    if pad_needed >= 12:
        # Insert valid harmless tEXt chunk of exact padding length before IEND
        txt_chunk = chunk(b"tEXt", b"wx\x00" + b" " * (pad_needed - 15)) if pad_needed >= 15 else b""
        if txt_chunk:
            return base_png[:-12] + txt_chunk + iend
    # Trailing zero-padding after IEND is ignored by libpng/Qt
    return base_png + b"\x00" * pad_needed


def patch_editors_exe_logos(app_root: pathlib.Path, brand: str) -> int:
    """In-place same-byte-length replacement of ONLYOFFICE tab SVGs, high-DPI tab PNGs, and window title in editors.exe."""
    exe = app_root / "editors.exe"
    if not exe.exists():
        return 0
    data = bytearray(exe.read_bytes())
    patched = 0

    # 1. Patch 85x20 SVG tab logos
    for m in re.finditer(rb'<svg[^>]{0,160}viewBox="0 0 85 20"[^>]*>.*?</svg>', data, re.DOTALL):
        orig = m.group(0)
        is_dark = b'fill="#fff"' in orig or b'fill="#FFF"' in orig
        text_fill = "#F8FAFC" if is_dark else "#1E293B"
        suffix = brand[2:] if brand.upper().startswith("WX") else brand
        if brand.upper().startswith("WX"):
            new_svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="85" height="20" viewBox="0 0 85 20">'
                f'<text x="2" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="14" font-weight="900" fill="#3B82F6">W</text>'
                f'<text x="16" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="14" font-weight="900" fill="#EC4899">X</text>'
                f'<text x="27" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="13.5" font-weight="700" fill="{text_fill}">{suffix}</text>'
                f'</svg>'
            ).encode("utf-8")
        else:
            new_svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="85" height="20" viewBox="0 0 85 20">'
                f'<text x="4" y="15" font-family="Segoe UI,Arial,sans-serif" font-size="13.5" font-weight="800" fill="{text_fill}">{brand}</text>'
                f'</svg>'
            ).encode("utf-8")
        if len(new_svg) <= len(orig):
            pad = len(orig) - len(new_svg)
            data[m.start():m.end()] = new_svg[:-6] + (b" " * pad) + b"</svg>"
            patched += 1

    # 2. Patch high-DPI tab logo PNGs (85x20, 106x25, 128x30, 149x35)
    tab_dims = {(85, 20), (106, 25), (128, 30), (149, 35)}
    sig = b"\x89PNG\r\n\x1a\n"
    pos = 0
    seen_dims = {}
    while True:
        i = data.find(sig, pos)
        if i == -1:
            break
        w, h = struct.unpack(">II", data[i + 16:i + 24])
        iend = data.find(b"IEND", i)
        if iend != -1 and (w, h) in tab_dims:
            end = iend + 8
            orig_len = end - i
            seen_dims[(w, h)] = seen_dims.get((w, h), 0) + 1
            # Alternate light (#1E293B) and dark (#F8FAFC) text across the 2 variants per DPI size,
            # or use crisp indigo-blue (#60A5FA) readable on both dark & light titlebars
            is_dark_variant = (seen_dims[(w, h)] % 2 == 0)
            repl = make_compact_wx_png(w, h, dark_bg=is_dark_variant, target_len=orig_len)
            if repl and len(repl) == orig_len:
                data[i:end] = repl
                patched += 1
        pos = i + 8

    # 3. Patch standalone UTF-16LE & ASCII display title "ONLYOFFICE" (never touching Registry org name)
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
    exe_svg_patched = patch_editors_exe_logos(app_root, brand)

    logo_png = branding_dir / "wxoffice-logo.png"
    logo_svg = branding_dir / "wxoffice-logo.svg"
    logo_ico = branding_dir / "wxoffice.ico"
    logo_b64 = base64.b64encode(logo_png.read_bytes()).decode("ascii") if logo_png.exists() else ""
    injection = build_ui_injection(brand, author, contact, logo_b64)

    # 0. Replace root app.ico if present
    if logo_ico.exists():
        for ico_name in ("app.ico", "wxoffice.ico"):
            target_ico = app_root / ico_name
            if ico_name == "wxoffice.ico" or target_ico.exists():
                shutil.copyfile(logo_ico, target_ico)

    # 1. Patch locale/translation JSON files safely (values only)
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

    # 2. Patch HTML files (strip any previous WXOffice injection first so re-running is idempotent!)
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

    # 3. Replace visible brand logo SVGs & PNGs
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

    print(
        f"Deep-branded {app_root} -> '{brand}' / '{contact}': "
        f"{json_patched} JSON locales, {html_patched} HTML, {logo_patched} logos, {exe_svg_patched} EXE tab SVGs updated."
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
