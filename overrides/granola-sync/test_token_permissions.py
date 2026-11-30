import importlib.util
import os
import stat
import tempfile
from pathlib import Path


MODULE = Path(__file__).with_name("granola_email_drafter.py")
spec = importlib.util.spec_from_file_location("granola_email_drafter", MODULE)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_private_writer_ignores_permissive_umask():
    previous = os.umask(0)
    try:
        with tempfile.TemporaryDirectory() as temp:
            token = Path(temp) / "nested" / "token.json"
            module._write_private_text(token, "synthetic")
            assert stat.S_IMODE(token.stat().st_mode) == 0o600
            assert stat.S_IMODE(token.parent.stat().st_mode) == 0o700
            token.chmod(0o644)
            module._write_private_text(token, "synthetic-existing-file")
            assert stat.S_IMODE(token.stat().st_mode) == 0o600
            assert token.read_text() == "synthetic-existing-file"
    finally:
        os.umask(previous)


if __name__ == "__main__":
    test_private_writer_ignores_permissive_umask()
