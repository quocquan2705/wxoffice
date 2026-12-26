#!/usr/bin/env python3
"""Deep-brand extracted ONLYOFFICE Desktop Editors portable folder to WXOffice safely."""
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


def replace_brand_text(val: str, brand: str, author: str) -> str:
    val = val.replace("ONLYOFFICE Desktop Editors", brand)
    val = val.replace("ONLYOFFICE Docs", brand)
    val = val.replace("ONLYOFFICE", brand)
    val = val.replace("Ascensio System SIA", author)
    return val


def walk_json_values(obj, brand: str, author: str):
    if isinstance(obj, str):
        return replace_brand_text(obj, brand, author)
    if isinstance(obj, list):
        return [walk_json_values(x, brand, author) for x in obj]
    if isinstance(obj, dict):
        # Preserve keys intact so app lookups never break; only replace display values
        return {k: walk_json_values(v, brand, author) for k, v in obj.items()}
    return obj


def brand_portable(stage_dir: pathlib.Path, brand: str, author: str, branding_dir: pathlib.Path) -> pathlib.Path:
    app_root = find_app_root(stage_dir)
    json_patched = 0
    html_patched = 0
    svg_patched = 0

    # 1. Patch all locale/translation JSON files safely (values only)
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
        updated_data = walk_json_values(data, brand, author)
        f.write_text(json.dumps(updated_data, ensure_ascii=False), encoding="utf-8")
        json_patched += 1

    # 2. Patch HTML titles and visible text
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
        updated = updated.replace("Ascensio System SIA", author)
        if updated != raw:
            f.write_text(updated, encoding="utf-8")
            html_patched += 1

    # 3. Replace visible brand logo SVGs with WXOffice logo SVG
    logo_svg = branding_dir / "wxoffice-logo.svg"
    if logo_svg.exists():
        for f in app_root.rglob("*.svg"):
            n = f.name.lower()
            if "logo" in n and not any(skip in n for skip in ("cloud", "nextcloud", "owncloud", "seafile", "dropbox", "google", "box", "moodle", "kdrive")):
                try:
                    shutil.copyfile(logo_svg, f)
                    svg_patched += 1
                except Exception:
                    pass

    print(
        f"Deep-branded {app_root} -> '{brand}' / '{author}': "
        f"{json_patched} JSON locales, {html_patched} HTML, {svg_patched} SVG logos updated."
    )
    return app_root


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--author", required=True)
    p.add_argument("--branding-dir", default="builder/branding")
    p.add_argument("--out-path-file", default="")
    args = p.parse_args()

    app_root = brand_portable(
        pathlib.Path(args.stage),
        args.brand,
        args.author,
        pathlib.Path(args.branding_dir),
    )
    if args.out_path_file:
        pathlib.Path(args.out_path_file).write_text(str(app_root.resolve()), encoding="utf-8")


if __name__ == "__main__":
    main()
