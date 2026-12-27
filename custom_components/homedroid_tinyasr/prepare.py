import hashlib
import json
import platform
import subprocess
from pathlib import Path
from . import ROOT


def prepare():
    if platform.machine().lower() not in ("aarch64", "arm64") or not Path("/etc/alpine-release").exists():
        raise RuntimeError("HomeDroid Alpine ARM64 required")
    checks = json.loads((ROOT / "checks.json").read_text())
    for name in ("hd-asr", "en-ru-uk.tzf", "silero_vad.onnx"):
        with (ROOT / name).open("rb") as src:
            if hashlib.file_digest(src, "sha256").hexdigest() != checks[name]:
                raise RuntimeError(f"Invalid file: {name}")
    engine = ROOT / "hd-asr"
    engine.chmod(0o755)
    subprocess.run([str(engine), "uk"], cwd=ROOT, input=bytes(16000),
                   stdout=subprocess.DEVNULL, check=True, timeout=30)
