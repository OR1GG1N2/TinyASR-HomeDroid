"""Keep the validated ARM64 runtime across Marketplace reinstalls."""
import hashlib
import json
import platform
import shutil
import subprocess
import tempfile
import threading
import urllib.request
import zipfile
from pathlib import Path

from . import ROOT

URL = "https://github.com/OR1GG1N2/TinyASR-HomeDroid/releases/download/v0.2.0/homedroid_tinyasr.zip"
SHA256 = "c78c4bef832d01f5699d050fba179cbe817de69c240161b81e4f82e4a57bc0e8"
FILES = ("hd-asr", "en-ru-uk.tzf", "silero_vad.onnx")
LOCK = threading.Lock()


def valid(folder):
    try:
        checks = json.loads((folder / "checks.json").read_text())
        for name in FILES:
            with (folder / name).open("rb") as src:
                if hashlib.file_digest(src, "sha256").hexdigest() != checks[name]:
                    return False
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def recover(stage):
    archive = stage / "release.zip"
    with urllib.request.urlopen(URL, timeout=60) as response, archive.open("wb") as dest:
        while chunk := response.read(262144):
            if dest.tell() + len(chunk) > 100 * 1024**2:
                raise RuntimeError("Unexpected TinyASR archive size")
            dest.write(chunk)
    with archive.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != SHA256:
            raise RuntimeError("TinyASR v0.2.0 ZIP checksum mismatch")
    with zipfile.ZipFile(archive) as package:
        for name in (*FILES, "checks.json"):
            with package.open("runtime/" + name) as src, (stage / name).open("wb") as dst:
                shutil.copyfileobj(src, dst)


def ensure_runtime():
    if valid(ROOT):
        return
    ROOT.mkdir(parents=True, exist_ok=True)
    bundled = Path(__file__).parent / "runtime"
    with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
        stage = Path(tmp)
        if valid(bundled):
            for name in (*FILES, "checks.json"):
                shutil.copyfile(bundled / name, stage / name)
        else:
            recover(stage)
        if not valid(stage):
            raise RuntimeError("Invalid TinyASR runtime")
        for name in (*FILES, "checks.json"):
            (stage / name).replace(ROOT / name)


def prepare():
    if platform.machine().lower() not in ("aarch64", "arm64") or not Path("/etc/alpine-release").exists():
        raise RuntimeError("HomeDroid Alpine ARM64 required")
    with LOCK:
        ensure_runtime()
        engine = ROOT / "hd-asr"
        engine.chmod(0o755)
        try:
            subprocess.run([str(engine), "uk"], cwd=ROOT, input=bytes(16000),
                           stdout=subprocess.DEVNULL, check=True, timeout=30)
        except subprocess.SubprocessError as err:
            raise RuntimeError(f"TinyASR ARM64 self-test failed: {err}") from err
