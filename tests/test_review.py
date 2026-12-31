"""Offline safety checks. All inputs are generated placeholders."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import review


class PolicyTest(unittest.TestCase):
    def test_reject_contents(self):
        for content in (b"Z" + b":/example", b"sample" + b"@example.org",
                        b"token" + b"=dummy", b"ghp_" + b"x"*30, b"\x00raw",
                        b"/tasks/" + b"123", b"sample" + b".png", b"0,1,"*30,
                        b"Patient" + b"ID", b"a" * (review.LIMIT + 1)):
            with self.assertRaises(ValueError):
                review.inspect(content, "synthetic")

    def test_index(self):
        for item in (b"100644 0 0\tstate/db", b"100644 0 0\ttest" + b".png",
                     b"120000 0 0\tREADME.md", b"160000 0 0\tLICENSE"):
            with patch.object(review, "git", return_value=item+b"\0"):
                with self.assertRaises(ValueError):
                    review.snapshot()

    def test_history(self):
        base, tip, old = "1"*40, "2"*40, "3"*40
        line = f"refs/heads/main {tip} refs/heads/main {base}"
        def fake(*args):
            if args[0] == "rev-parse":
                return base.encode()
            if args[0] == "rev-list":
                return (tip + "\n" + old).encode()
            if args[0] == "show" and args[2] != "--format=%B":
                return b"HuaideJ0hn <HuaideJ0hn" + b"@users.noreply.github.com>"
            return b"ok"
        with patch.object(review, "git", side_effect=fake), \
                patch.object(review, "snapshot", side_effect=[None, ValueError("earlier")]) as check:
            with self.assertRaisesRegex(ValueError, "earlier"):
                review.outgoing("origin", review.REMOTE, [line])
            self.assertEqual(check.call_count, 2)
        with patch.object(review, "git", side_effect=fake), patch.object(review, "snapshot"), \
                patch.dict(review.os.environ, {"CVAT_APPROVED_COMMIT": ""}):
            with self.assertRaisesRegex(ValueError, "No approval"):
                review.outgoing("origin", review.REMOTE, [line])


if __name__ == "__main__":
    unittest.main()
