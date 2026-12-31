"""Generate synthetic overlapping objects only. No private fixtures."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Record

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "components/export"))
from independent_png import _decode, write_masks


class ExportTest(unittest.TestCase):
    def test_overlap(self):
        # Same label, two squares, one extra pixel on the first square.
        shapes = [Record(type="mask", label="demo", points=points, z_order=i, group=0)
                  for i, points in enumerate(([0, 16, 1, 1, 4, 4], [0, 16, 3, 3, 6, 6]))]
        frame = Record(name="synthetic", frame=0, task_id=0, width=8, height=8,
                       subset="default", labeled_shapes=shapes)
        data = Record(group_by_frame=lambda include_empty: [frame])
        expected = np.zeros((2, 8, 8), dtype=np.uint8)
        expected[0, 1:5, 1:5] = 255
        expected[1, 3:7, 3:7] = 255
        for edited in (False, True):
            if edited:
                shapes[0].points = [0, 4, 1, 4, 1, 4, 1, 5, 1, 1, 5, 4]
                expected[0, 4, 5] = 255
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                write_masks(data, root)
                row = json.loads((root / "manifest.jsonl").read_text("utf-8"))
                self.assertEqual(len(row["masks"]), 2)
                actual = []
                for item in row["masks"]:
                    with Image.open(root / item["file"]) as image:
                        self.assertEqual(image.mode, "L")
                        actual.append(np.array(image))
                np.testing.assert_array_equal(actual, expected)
                self.assertEqual(np.count_nonzero(actual[0] & actual[1]), 4 + int(edited))

    def test_invalid_and_thin(self):
        with self.assertRaises(ValueError):
            _decode([0, 2, 0, 0, 1, 1], 2, 2)
        pixels, count = _decode([0, 7, 1, 0, 1, 6], 3, 7)
        self.assertEqual(count, 7)
        self.assertTrue(np.all(pixels[:, 1] == 255))


if __name__ == "__main__":
    unittest.main()
