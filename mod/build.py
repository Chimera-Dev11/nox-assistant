"""Builds nox-helper.jar. It only needs Java 17 or newer: python3 mod/build.py"""
import subprocess, tempfile, zipfile
from pathlib import Path
HERE = Path(__file__).parent
with tempfile.TemporaryDirectory() as out:
    subprocess.run(["javac", "--release", "17", "-Xlint:all", "-sourcepath", str(HERE / "stub"), "-d", out, str(HERE / "src/nox/Helper.java")], check=True)
    with zipfile.ZipFile(HERE.parent / "nox-helper.jar", "w", zipfile.ZIP_DEFLATED) as jar:
        for name, data in [("fabric.mod.json", (HERE / "fabric.mod.json").read_bytes()), *sorted((f"nox/{p.name}", p.read_bytes()) for p in Path(out, "nox").iterdir())]:
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))                    # the same every time
            info.compress_type = zipfile.ZIP_DEFLATED
            jar.writestr(info, data)
print("nox-helper.jar is ready")
