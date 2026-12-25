#!/usr/bin/env python3
"""surf_meister_v3_final2: the spawn hall keeps a readable ceiling and upper walls without bands.

The ceiling's baked light is about 0.02, so its map-tier row must carry no darkening tint. The upper wall's texture must have no
horizontal ribs or joints: the brightness of its rows may vary by at most 5 of 255 (the slab it replaced varies by 10). The measured part
needs the texture library and Pillow, and is skipped without them.

    python3 -P tools/test_map_rules.py
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules" / "surf_meister_v3_final2" / "textures.tsv"
CEILING, WALL = "de_train/train_metalceiling_02", "concrete/concretewall010b"
MAX_BAND = 5.0


def rows():
    out = {}
    for line in RULES.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            cols = [c.strip() for c in line.split("\t")] + ["", ""]
            out[cols[0]] = cols[1:3]
    return out


def band(path):
    """Standard deviation of the mean brightness of the image's rows, 0..255."""
    from PIL import Image
    with Image.open(path) as im:
        im = im.convert("L")
        means = list(im.resize((1, im.height), Image.BOX).tobytes())
    mid = sum(means) / len(means)
    return (sum((m - mid) ** 2 for m in means) / len(means)) ** 0.5


class MeisterHall(unittest.TestCase):
    def test_ceiling_is_not_tinted_dark(self):
        self.assertIn(CEILING, rows())
        self.assertEqual(rows()[CEILING][1], "")

    def test_upper_wall_has_no_bands(self):
        self.assertIn(WALL, rows())
        name = rows()[WALL][0]
        self.assertTrue(name.startswith("pbr_"), name)
        self.assertNotEqual(name, "pbr_concrete_slab_wall")
        store = next((d for d in (ROOT / ".stores" / "pbr-library", ROOT / "pbr-library") if d.is_dir()), None)
        if store is None:
            self.skipTest("no texture library")
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("no Pillow")
        albedo = store / name[4:] / "1k" / "albedo.webp"
        self.assertLessEqual(band(albedo), MAX_BAND)
        slab = store / "concrete_slab_wall" / "1k" / "albedo.webp"
        if slab.is_file():
            self.assertGreater(band(slab), MAX_BAND)


if __name__ == "__main__":
    unittest.main()
