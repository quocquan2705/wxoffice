#!/usr/bin/env python3
"""Deep-brand ONLYOFFICE Desktop Editors portable package to WXOffice (Dark Mode + Clean UI + Contact)."""
import argparse
import json
import pathlib
import re
import shutil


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


def build_ui_injection(brand: str, contact: str) -> str:
    return f"""
<!-- WXOffice Custom Modern Dark UI & Author Contact -->
<style id="wxoffice-custom-theme">
  /* Clean up Cloud / Promo / External Marketing Clutter */
  a[href*="onlyoffice.com"],
  a[href*="docspace"],
  [data-id="cloud"],
  [data-id="connect-cloud"],
  #btn-connect-cloud,
  #panel-clouds,
  .cloud-providers,
  .promo-banner,
  .banner-promo,
  .about-links {{ display: none !important; }}

  /* Modern WXOffice accent polish */
  .wxoffice-contact-badge {{
    position: fixed;
    right: 14px;
    bottom: 10px;
    z-index: 99999;
    padding: 5px 12px;
    border-radius: 999px;
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 11.5px;
    font-weight: 600;
    color: #f8fafc;
    background: linear-gradient(135deg, rgba(15,23,42,0.92), rgba(30,41,59,0.92));
    border: 1px solid rgba(236,72,153,0.45);
    box-shadow: 0 4px 14px rgba(0,0,0,0.28);
    pointer-events: none;
    letter-spacing: 0.2px;
  }}
  .wxoffice-contact-badge b {{
    background: linear-gradient(90deg, #60a5fa, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
</style>
<script>
  document.addEventListener("DOMContentLoaded", function () {{
    if (document.getElementById("wxoffice-contact-badge")) return;
    var isEditorFrame = /documenteditor|spreadsheeteditor|presentationeditor|pdfeditor/i.test(location.href);
    if (isEditorFrame) return;
    var el = document.createElement("div");
    el.id = "wxoffice-contact-badge";
    el.className = "wxoffice-contact-badge";
    el.innerHTML = "<b>{brand}</b> &nbsp;•&nbsp; Liên hệ tác giả: {contact}";
    document.body && document.body.appendChild(el);
  }});
</script>
"""


def brand_portable(stage_dir: pathlib.Path, brand: str, author: str, contact: str, branding_dir: pathlib.Path) -> pathlib.Path:
    app_root = find_app_root(stage_dir)
    json_patched = 0
    html_patched = 0
    logo_patched = 0
    injection = build_ui_injection(brand, contact)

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

    # 2. Patch HTML titles, visible brand text, and inject modern Dark/Clean UI CSS + Author Contact badge
    for f in app_root.rglob("*.html"):
        try:
            raw = f.read_text(encoding="utf-8")
        except Exception:
            continue
        updated = re.sub(
            r"<title>[^<]*ONLYOFFICE[^<]*</title>",
            f"<title>{brand}</title>",
            raw,
            flags=re.IGNORECASE,
        )
        updated = updated.replace("ONLYOFFICE Desktop Editors", brand)
        updated = updated.replace("Ascensio System SIA", contact)
        if "wxoffice-custom-theme" not in updated and "</head>" in updated.lower():
            updated = re.sub(r"</head>", injection + "\n</head>", updated, count=1, flags=re.IGNORECASE)
        if updated != raw:
            f.write_text(updated, encoding="utf-8")
            html_patched += 1

    # 3. Replace visible brand logo SVGs & PNGs with approved 3D WX logo
    skip_words = ("cloud", "nextcloud", "owncloud", "seafile", "dropbox", "google", "box", "moodle", "kdrive", "zotero", "mendeley")
    logo_svg = branding_dir / "wxoffice-logo.svg"
    logo_png = branding_dir / "wxoffice-logo.png"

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
        f"{json_patched} JSON locales, {html_patched} HTML, {logo_patched} logos updated."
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
