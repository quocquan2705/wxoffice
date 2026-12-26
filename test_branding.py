#!/usr/bin/env python3
"""Self-test for portable branding script, workflow, and Inno Setup template."""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).parent

iss = (ROOT / "installer" / "setup.iss").read_text(encoding="utf-8")
for token in ("MyAppName", "MyAppPublisher", "MyAppAuthor", "UserName", "UIlang", "vi-VN"):
    assert token in iss, f"Missing {token} in setup.iss"

wf = (ROOT / ".github" / "workflows" / "build-windows.yml").read_text(encoding="utf-8")
for token in ("DesktopEditors_x64.zip", "brand-portable.py", "setup.iss", "upload-artifact@v4"):
    assert token in wf, f"Missing {token} in build-windows.yml"

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    sub = t / "DesktopEditors"
    (sub / "editors" / "web-apps" / "locale").mkdir(parents=True)
    (sub / "DesktopEditors.exe").write_bytes(b"MZ")
    html = sub / "editors" / "web-apps" / "index.html"
    html.write_text("<title>ONLYOFFICE</title><h1>ONLYOFFICE Desktop Editors</h1>", encoding="utf-8")
    loc = sub / "editors" / "web-apps" / "locale" / "vi.json"
    loc.write_text('{"appTitle": "ONLYOFFICE Desktop Editors", "vendor": "Ascensio System SIA", "short": "ONLYOFFICE"}', encoding="utf-8")
    logo = sub / "editors" / "web-apps" / "logo.svg"
    logo.write_text("<svg>old</svg>", encoding="utf-8")
    out_file = t / "root.txt"

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "brand-portable.py"),
            "--stage", str(t),
            "--brand", "WXOffice",
            "--author", "quocquan2705",
            "--branding-dir", str(ROOT / "branding"),
            "--out-path-file", str(out_file),
        ],
        check=True,
    )

    assert pathlib.Path(out_file.read_text(encoding="utf-8").strip()) == sub.resolve()
    patched = html.read_text(encoding="utf-8")
    assert "<title>WXOffice</title>" in patched
    assert "<h1>WXOffice</h1>" in patched
    loc_data = loc.read_text(encoding="utf-8")
    assert "ONLYOFFICE" not in loc_data and "Ascensio" not in loc_data and "WXOffice" in loc_data and "quocquan2705" in loc_data
    assert "WXOffice" in logo.read_text(encoding="utf-8")

print("ALL WXOFFICE BUILDER TESTS PASSED")
