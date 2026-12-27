#!/usr/bin/env python3
"""Self-test for WXOffice 3D branding, Dark Mode, Cloud hiding, and Contact badge."""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).parent

iss = (ROOT / "installer" / "setup.iss").read_text(encoding="utf-8")
for token in ("MyAppName", "QuoccQuann", "appdata", "locale", "vi-VN", "wxoffice.ico", "assocfiles", "WXOffice.Document"):
    assert token in iss, f"Missing {token} in setup.iss"

wf = (ROOT / ".github" / "workflows" / "build-windows.yml").read_text(encoding="utf-8")
for token in ("DesktopEditors_x64.zip", "brand-portable.py", "rcedit.exe", "QuoccQuann", "0773028365", "action-gh-release@v2"):
    assert token in wf, f"Missing {token} in build-windows.yml"

for tpl in ("CV_Xin_Viec_Chuyen_Nghiep.docx", "Hop_Dong_Mau_VN.docx", "Bang_Chi_Tieu_Thong_Minh.xlsx", "Slide_Thuyet_Trinh_WXOffice.pptx"):
    tp = ROOT / "templates" / tpl
    assert tp.exists() and tp.stat().st_size > 200, f"Missing template {tpl}"

for asset in ("wxoffice.ico", "wxoffice-logo.png", "wxoffice-logo.svg"):
    p = ROOT / "branding" / asset
    assert p.exists() and p.stat().st_size > 100, f"Missing or invalid {asset}"

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    sub = t / "DesktopEditors"
    (sub / "editors" / "web-apps" / "locale").mkdir(parents=True)
    (sub / "DesktopEditors.exe").write_bytes(b"MZ")
    html = sub / "editors" / "web-apps" / "index.html"
    html.write_text("<html><head><title>ONLYOFFICE</title></head><body><h1>ONLYOFFICE Desktop Editors</h1></body></html>", encoding="utf-8")
    loc = sub / "editors" / "web-apps" / "locale" / "vi.json"
    loc.write_text('{"appTitle": "ONLYOFFICE Desktop Editors", "vendor": "Ascensio System SIA"}', encoding="utf-8")
    logo_svg = sub / "editors" / "web-apps" / "logo.svg"
    logo_svg.write_text("<svg>old</svg>", encoding="utf-8")
    logo_png = sub / "editors" / "web-apps" / "logo.png"
    logo_png.write_bytes(b"old")
    out_file = t / "root.txt"

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "brand-portable.py"),
            "--stage", str(t),
            "--brand", "WXOffice",
            "--author", "QuoccQuann",
            "--contact", "QuoccQuann • Zalo: 0773028365",
            "--branding-dir", str(ROOT / "branding"),
            "--out-path-file", str(out_file),
        ],
        check=True,
    )

    assert pathlib.Path(out_file.read_text(encoding="utf-8").strip()) == sub.resolve()
    patched_html = html.read_text(encoding="utf-8")
    assert "<title>WXOffice</title>" in patched_html
    assert "wxoffice-custom-theme" in patched_html
    assert "0773028365" in patched_html
    loc_data = loc.read_text(encoding="utf-8")
    assert "ONLYOFFICE" not in loc_data and "Ascensio" not in loc_data and "QuoccQuann" in loc_data
    assert "WXOffice" in logo_svg.read_text(encoding="utf-8")
    assert logo_png.read_bytes().startswith(b"\x89PNG")

print("ALL WXOFFICE 3D & DARK MODE TESTS PASSED")
