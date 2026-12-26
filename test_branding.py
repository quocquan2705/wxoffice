#!/usr/bin/env python3
"""Self-test for branding script, config, workflow, and Inno Setup template."""
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).parent

# 1. Validate config.json
cfg = json.loads((ROOT / "branding" / "config.json").read_text(encoding="utf-8"))
assert "brandName" in cfg and "authorName" in cfg

# 2. Validate Inno Setup template defines required macros & registry defaults
iss = (ROOT / "installer" / "setup.iss").read_text(encoding="utf-8")
for token in ("MyAppName", "MyAppPublisher", "MyAppAuthor", "UserName", "UIlang", "vi-VN"):
    assert token in iss, f"Missing {token} in setup.iss"

# 3. Validate GitHub Actions workflow exists & contains key steps
wf = (ROOT / ".github" / "workflows" / "build-windows.yml").read_text(encoding="utf-8")
for token in ("workflow_dispatch", "windows-latest", "apply-branding.py", "setup.iss", "upload-artifact@v4"):
    assert token in wf, f"Missing {token} in build-windows.yml"

# 4. Run apply-branding.py against a temporary mock ONLYOFFICE tree
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    (t / "build_tools").mkdir()
    (t / "build_tools" / "config").write_text("branding_name=onlyoffice\n", encoding="utf-8")
    (t / "desktop-apps" / "win").mkdir(parents=True)
    rc = t / "desktop-apps" / "win" / "app.rc"
    rc.write_text(
        'VALUE "CompanyName", "Ascensio System SIA"\n'
        'VALUE "ProductName", "ONLYOFFICE Desktop Editors"\n'
        'VALUE "LegalCopyright", "Copyright Ascensio"\n',
        encoding="utf-8",
    )

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "apply-branding.py"),
            "--root", str(t),
            "--config", str(ROOT / "branding" / "config.json"),
            "--brand", "Minh Office Pro",
            "--author", "Nguyen Van Minh",
            "--version", "2.0.0",
        ],
        check=True,
    )

    patched_rc = rc.read_text(encoding="utf-8")
    assert 'VALUE "ProductName", "Minh Office Pro"' in patched_rc
    assert 'VALUE "CompanyName", "Nguyen Van Minh"' in patched_rc
    assert "Ascensio System SIA" not in patched_rc

    manifest = json.loads((t / "branding_resolved.json").read_text(encoding="utf-8"))
    assert manifest["brandName"] == "Minh Office Pro"
    assert manifest["authorName"] == "Nguyen Van Minh"
    assert manifest["version"] == "2.0.0"

print("ALL BUILDER & BRANDING TESTS PASSED")
