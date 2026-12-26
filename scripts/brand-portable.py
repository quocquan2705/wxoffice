#!/usr/bin/env python3
"""Apply brand name & author into extracted ONLYOFFICE Desktop Editors portable folder."""
import argparse
import pathlib
import sys


def find_app_root(stage_dir: pathlib.Path) -> pathlib.Path:
    if (stage_dir / "DesktopEditors.exe").exists():
        return stage_dir
    for exe in stage_dir.rglob("DesktopEditors.exe"):
        return exe.parent
    raise FileNotFoundError(f"DesktopEditors.exe not found under {stage_dir}")


def brand_portable(stage_dir: pathlib.Path, brand: str, author: str) -> pathlib.Path:
    app_root = find_app_root(stage_dir)
    patched = 0

    # Safely replace visible UI branding strings in HTML & locale JSON files only
    editors_dir = app_root / "editors"
    if editors_dir.exists():
        for ext in ("*.html", "*.json"):
            for f in editors_dir.rglob(ext):
                try:
                    raw = f.read_text(encoding="utf-8")
                except Exception:
                    continue
                updated = raw.replace("ONLYOFFICE Desktop Editors", brand)
                if f.name.endswith(".html"):
                    updated = updated.replace("<title>ONLYOFFICE</title>", f"<title>{brand}</title>")
                if updated != raw:
                    f.write_text(updated, encoding="utf-8")
                    patched += 1

    print(f"Branded portable root: {app_root} ({patched} UI files updated for '{brand}' / '{author}')")
    return app_root


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--author", required=True)
    p.add_argument("--out-path-file", default="")
    args = p.parse_args()

    app_root = brand_portable(pathlib.Path(args.stage), args.brand, args.author)
    if args.out_path_file:
        pathlib.Path(args.out_path_file).write_text(str(app_root.resolve()), encoding="utf-8")


if __name__ == "__main__":
    main()
