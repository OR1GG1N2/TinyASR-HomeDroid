"""Exercise recovery with no bundled files and offline restart."""
import hashlib
import io
import json
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

source = Path("custom_components/homedroid_tinyasr/prepare.py").read_text()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "cache"
    scope = {"ROOT": root, "__file__": str(Path(directory) / "prepare.py")}
    exec(source.replace("from . import ROOT", ""), scope)
    data = io.BytesIO()
    checks = {}
    with zipfile.ZipFile(data, "w") as out:
        for name in scope["FILES"]:
            out.writestr("runtime/" + name, name)
            checks[name] = hashlib.sha256(name.encode()).hexdigest()
        out.writestr("runtime/checks.json", json.dumps(checks))
    payload = data.getvalue()
    scope["SHA256"] = hashlib.sha256(payload).hexdigest()
    with patch("urllib.request.urlopen", side_effect=lambda *a, **kw: io.BytesIO(payload)) as get:
        ensure = scope["ensure_runtime"]
        ensure()
        ensure()
        assert get.call_count == 1
        (root / "checks.json").unlink()
        ensure()
        assert get.call_count == 2 and scope["valid"](root)
        (root / "hd-asr").write_bytes(b"bad")
        scope["SHA256"] = "wrong"
        try:
            ensure()
        except RuntimeError:
            pass
        else:
            raise AssertionError("Invalid archive accepted")
        assert (root / "hd-asr").read_bytes() == b"bad"
print("Recovery, offline restart and checksum rejection passed")
