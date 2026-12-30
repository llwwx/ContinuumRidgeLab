"""Regressions for band area."""

import json
import unittest
from pathlib import Path

from continuumridgelab import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="band_area"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class BandAreaTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("band_area.report"))
        self.assertEqual(data, example())

    def test_partial_segments_integrate_to_known_area(self):
        got = analyze(example(), ROOT)["details"]["bands"][0]
        self.assertEqual(got, {"id": "visible", "area": 56.25, "mean_depth": 0.375})

    def test_partition_adds_to_whole_without_double_counting(self):
        for split in [430, 500, 675]:
            data = example()
            data["bands"] = [
                {"id": "l", "start": 400, "end": split},
                {"id": "r", "start": split, "end": 700},
            ]
            got = analyze(data, ROOT)
            self.assertAlmostEqual(
                sum(b["area"] for b in got["details"]["bands"]), got["summary"]["absorption_area"]
            )

    def test_flat_spectrum_and_interval_inside_one_segment(self):
        data = dict(example(), bands=[{"id": "i", "start": 550, "end": 650}])
        self.assertEqual(analyze(data, ROOT)["details"]["bands"][0]["mean_depth"], 0.25)
        data["reflectance"] = [0.1] * 3
        self.assertEqual(analyze(data, ROOT)["details"]["bands"][0]["area"], 0)

    def test_no_extrapolation_or_duplicate_identifiers(self):
        b = example()["bands"][0]
        for bands in [
            [],
            [b, b],
            [dict(b, start=399)],
            [dict(b, end=710)],
            [dict(b, end=450)],
            [dict(b, start=True)],
            [b] * 65,
        ]:
            with self.assertRaises(ValueError):
                analyze(dict(example(), bands=bands), ROOT)
