#!/usr/bin/env python3
"""Apply custom brand, author, and default language into ONLYOFFICE source/build_tools."""
import argparse
import json
import pathlib
import re
import sys


def load_config(path: pathlib.Path, overrides: dict) -> dict:
    cfg = json.loads(path.read_text(encoding="utf-8"))
    for k, v in overrides.items():
        if v:
            cfg[k] = v
    return cfg


def patch_file(file_path: pathlib.Path, replacements: list[tuple[str, str]]) -> bool:
    if not file_path.exists():
        return False
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    new_text = text
    for pattern, repl in replacements:
        new_text = re.sub(pattern, repl, new_text)
    if new_text != text:
        file_path.write_text(new_text, encoding="utf-8")
        return True
    return False


def apply_branding(root: pathlib.Path, cfg: dict) -> list[str]:
    changed = []
    brand = cfg["brandName"]
    company = cfg["companyName"]
    author = cfg["authorName"]
    copyright_txt = cfg["copyright"]

    # 1. Patch build_tools branding/product config if present
    bt_cfg = root / "build_tools" / "config"
    if bt_cfg.exists():
        patch_file(bt_cfg, [
            (r"branding_name=.*", f"branding_name={cfg['shortName']}"),
        ])
        changed.append(str(bt_cfg))

    # 2. Patch desktop-apps product/company strings (win-linux/app/main.cpp, .pro, .rc, package.json)
    desktop_dir = root / "desktop-apps"
    if desktop_dir.exists():
        targets = [
            *desktop_dir.rglob("*.rc"),
            *desktop_dir.rglob("*.pro"),
            *desktop_dir.rglob("app_info.h"),
            *desktop_dir.rglob("brand.h"),
        ]
        reps = [
            (r"ONLYOFFICE Desktop Editors", brand),
            (r"Ascensio System SIA", company),
            (r'VALUE "CompanyName",\s*"[^"]*"', f'VALUE "CompanyName", "{company}"'),
            (r'VALUE "ProductName",\s*"[^"]*"', f'VALUE "ProductName", "{brand}"'),
            (r'VALUE "LegalCopyright",\s*"[^"]*"', f'VALUE "LegalCopyright", "{copyright_txt}"'),
        ]
        for f in targets:
            if patch_file(f, reps):
                changed.append(str(f))

    # 3. Write branding manifest for Inno Setup & post-install defaults
    manifest_path = root / "branding_resolved.json"
    manifest_path.write_text(json.dumps({
        "brandName": brand,
        "shortName": cfg["shortName"],
        "authorName": author,
        "companyName": company,
        "copyright": copyright_txt,
        "version": cfg["version"],
        "defaultLang": cfg["defaultLang"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    changed.append(str(manifest_path))
    return changed


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True, help="Workspace root containing build_tools / desktop-apps")
    p.add_argument("--config", default="branding/config.json")
    p.add_argument("--brand", default="")
    p.add_argument("--author", default="")
    p.add_argument("--version", default="")
    args = p.parse_args()

    cfg = load_config(pathlib.Path(args.config), {
        "brandName": args.brand,
        "authorName": args.author,
        "companyName": args.author or args.brand,
        "copyright": f"Copyright (C) 2026 {args.author}" if args.author else "",
        "version": args.version,
    })
    changed = apply_branding(pathlib.Path(args.root), cfg)
    print(f"Branding applied ({cfg['brandName']} / {cfg['authorName']}): {len(changed)} file(s) updated.")


if __name__ == "__main__":
    main()
