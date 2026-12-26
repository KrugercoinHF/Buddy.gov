import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "content_registry.py"
SPEC = importlib.util.spec_from_file_location("content_registry", MODULE)
registry = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(registry)

class ContentRegistryTests(unittest.TestCase):
    def test_manifest_hash_and_secret_exclusion(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "notes.txt").write_text("hello sovereign bank", encoding="utf-8")
            (root / ".env").write_text("TOKEN=do-not-index", encoding="utf-8")
            args = type("Args", (), {
                "directory": str(root), "output": None,
                "repo": "example/docs", "sign_key": None, "encrypt_to": None
            })()
            self.assertEqual(registry.add(args), 0)
            manifest = root / ".sovereign" / "manifest.jsonl"
            rows = [json.loads(line) for line in manifest.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["path"], "notes.txt")
            self.assertEqual(rows[0]["sha256"], hashlib.sha256(b"hello sovereign bank").hexdigest())

if __name__ == "__main__":
    unittest.main()
