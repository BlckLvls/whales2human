"""Small controls for T-109. Run with python3 -I experiments/test_source_audit.py."""
import csv
import hashlib
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source_audit import declarations, report, snapshot

DIGEST = "a1" * 32


def compare(*texts):
    with redirect_stdout(io.StringIO()) as output:
        report((str(i), text.encode()) for i, text in enumerate(texts, 1))
    return output.getvalue()


class AuditTests(unittest.TestCase):
    def test_different_titles(self):
        out = compare("## S23 Watkins", "## S23 Norway")
        self.assertIn("S23 'Watkins': 1:1", out)
        self.assertIn("S23 'Norway': 2:1", out)

    def test_aliases_without_prefix_merging(self):
        out = compare("## S13 One\n" + DIGEST, "## S13A Two\n" + DIGEST.upper(),
                      "## S-RETAG\n" + DIGEST + " " + DIGEST)
        self.assertIn("Repeated IDs: 0", out)
        self.assertIn(DIGEST + " (3 IDs, 3 headings)", out)

    def test_matching_titles_and_ids(self):
        out = compare(*(f"## S19A Same\n{DIGEST}" for _ in range(2)))
        self.assertIn("Repeated IDs: 1. With different titles: 0", out)
        self.assertNotIn(DIGEST, out)

    def test_boundaries(self):
        text = (f"## Use log\n| S14 | {DIGEST} |\n```md\n## S16 Example\n```\n"
                f"## S14 Real\n{DIGEST}0\n## Notes\n{DIGEST}")
        self.assertEqual(list(declarations(text)), [("S14", "Real", 6, set())])

    def test_incomplete_or_altered_snapshot_never_prints_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "heads.tsv"
            data = b"## S14 Example"
            with manifest.open("w", newline="") as stream:
                writer = csv.writer(stream, delimiter="\t")
                writer.writerow(["pr", "ledger_sha256"])
                for i in range(1, 100):
                    writer.writerow([i, hashlib.sha256(data).hexdigest()])
                    if i < 99:
                        (root / f"{i}.md").write_bytes(data)
            with redirect_stdout(io.StringIO()) as output:
                with self.assertRaises(FileNotFoundError):
                    report(snapshot(root, manifest))
                (root / "99.md").write_bytes(data + b" ")
                with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
                    report(snapshot(root, manifest))
            self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
