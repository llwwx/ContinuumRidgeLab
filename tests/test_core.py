import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from continuumridgelab import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"
GOOD = json.loads((ROOT / "clean.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "flagged.json").read_text(encoding="utf-8"))


class AcceptanceTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(analyze(GOOD, ROOT)["ok"])

    def test_negative(self):
        self.assertFalse(analyze(BAD, ROOT)["ok"])

    def test_deterministic(self):
        self.assertEqual(analyze(GOOD, ROOT), analyze(GOOD, ROOT))

    def test_cli_positive_negative(self):
        for name, code in [("clean", 0), ("flagged", 1)]:
            with self.subTest(name=name):
                p = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "continuumridgelab",
                        str(ROOT / (name + ".json")),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, code, p.stderr)
                self.assertEqual(json.loads(p.stdout), analyze(GOOD if code == 0 else BAD, ROOT))

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"x":1,"x":2}', encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-m", "continuumridgelab", str(p), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("duplicate JSON key", r.stderr)

    def test_triangle(self):
        r = analyze(BAD, ROOT)
        self.assertAlmostEqual(r["summary"]["absorption_area"], 0.75)
        self.assertEqual(r["summary"]["peak_depth"], 0.5)

    def test_irregular_hull(self):
        r = analyze(
            {"wavelengths": [0, 1, 3, 4], "reflectance": [1, 3, 1.5, 1], "max_depth": 1}, ROOT
        )
        self.assertEqual(r["details"]["hull_indices"], [0, 1, 3])
        self.assertAlmostEqual(r["details"]["continuum"][2], 5 / 3)

    def test_order(self):
        with self.assertRaises(ValueError):
            analyze(dict(GOOD, wavelengths=[1, 1, 2]), ROOT)

    def test_envelope_against_all_chords(self):
        import random

        rng = random.Random(81)
        for _ in range(40):
            x = sorted(rng.sample(range(1, 100), 8))
            y = [rng.uniform(0.1, 1.2) for _ in x]
            r = analyze({"wavelengths": x, "reflectance": y, "max_depth": 1}, ROOT)
            for i, xx in enumerate(x):
                # The upper convex hull is the maximum interpolated chord at each x.
                oracle = max(
                    [y[i]]
                    + [
                        y[a] + (y[b] - y[a]) * (xx - x[a]) / (x[b] - x[a])
                        for a in range(i + 1)
                        for b in range(max(i, a + 1), len(x))
                    ]
                )
                self.assertAlmostEqual(r["details"]["continuum"][i], oracle)

    def test_endpoints_preserved_when_dynamic_range_is_large(self):
        r = analyze({"wavelengths": [1, 2], "reflectance": [1e16, 1], "max_depth": 0}, ROOT)
        self.assertEqual(r["details"]["continuum"], [1e16, 1])
        self.assertEqual(r["details"]["depth"], [0, 0])
        self.assertTrue(r["ok"])

    def test_cross_product_overflow_cannot_discard_peak(self):
        r = analyze(
            {
                "wavelengths": [0, 1e200, 2e200],
                "reflectance": [1, 2e200, 3e200],
                "max_depth": 0,
            },
            ROOT,
        )
        self.assertEqual(r["details"]["hull_indices"], [0, 1, 2])
        self.assertEqual(r["details"]["depth"], [0, 0, 0])

    def test_spectrum_rejects_infinite_span(self):
        with self.assertRaises(ValueError):
            analyze(
                {"wavelengths": [-1e308, 1e308], "reflectance": [1, 1], "max_depth": 0},
                ROOT,
            )
