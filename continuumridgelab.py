"""Measure absorption relative to a piecewise-linear upper hull."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ContinuumRidgeLab"
TAGLINE = "Measure absorption relative to a piecewise-linear upper hull."


def _band_areas(x, depth, bands):
    """Integrate a globally normalized depth curve over clipped segments."""
    from bisect import bisect_right

    if not 1 <= len(bands) <= 64:
        raise ValueError("supply 1 to 64 bands")
    seen = set()
    out = []
    for band in bands:
        name = band["id"]
        start, end = num(band["start"]), num(band["end"])
        if (
            not isinstance(name, str)
            or not name
            or name in seen
            or not x[0] <= start < end <= x[-1]
        ):
            raise ValueError("invalid band identifier or range")
        seen.add(name)
        area = 0.0
        for i in range(bisect_right(x, start) - 1, len(x) - 1):
            if x[i] >= end:
                break
            left, right = max(x[i], start), min(x[i + 1], end)
            span = x[i + 1] - x[i]
            change = depth[i + 1] - depth[i]
            a = depth[i] + change * ((left - x[i]) / span)
            b = depth[i] + change * ((right - x[i]) / span)
            area += (a + b) * 0.5 * (right - left)
        out.append({"id": name, "area": num(area), "mean_depth": num(area / (end - start))})
    return out


def analyze(data, base_dir):
    if not isinstance(data["wavelengths"], list) or not isinstance(data["reflectance"], list):
        raise ValueError("spectrum arrays required")
    x = list(map(num, data["wavelengths"]))
    y = list(map(num, data["reflectance"]))
    cap = num(data["max_depth"])
    if (
        len(x) != len(y)
        or len(x) < 2
        or any(b <= a for a, b in zip(x, x[1:], strict=False))
        or not math.isfinite(x[-1] - x[0])
        or min(y) <= 0
        or not 0 <= cap <= 1
    ):
        raise ValueError("invalid spectrum")
    hull = []
    for i in range(len(x)):
        while len(hull) > 1:
            a, b = hull[-2:]
            left, right = y[b] - y[a], y[i] - y[b]
            # Normalization preserves slope ordering without overflowing cross-products.
            y_scale = max(abs(left), abs(right))
            x_left, x_right = x[b] - x[a], x[i] - x[b]
            x_scale = max(x_left, x_right)
            if y_scale and (left / y_scale) * (x_right / x_scale) > (right / y_scale) * (
                x_left / x_scale
            ):
                break
            hull.pop()
        hull.append(i)
    continuum = [0.0] * len(x)
    for a, b in zip(hull, hull[1:], strict=False):
        for j in range(a, b + 1):
            # Interpolate from the smaller ordinate to avoid catastrophic cancellation.
            if y[a] <= y[b]:
                continuum[j] = y[a] + (y[b] - y[a]) * ((x[j] - x[a]) / (x[b] - x[a]))
            else:
                continuum[j] = y[b] + (y[a] - y[b]) * ((x[b] - x[j]) / (x[b] - x[a]))
        continuum[a], continuum[b] = y[a], y[b]
    ratio = [min(1.0, v / c) for v, c in zip(y, continuum, strict=False)]
    depth = [1 - v for v in ratio]
    peak = max(range(len(x)), key=lambda i: depth[i])
    area = sum((depth[i] + depth[i + 1]) * 0.5 * (x[i + 1] - x[i]) for i in range(len(x) - 1))
    result = report(
        depth[peak] <= cap,
        {
            "samples": len(x),
            "hull_vertices": len(hull),
            "peak_depth": depth[peak],
            "peak_wavelength": x[peak],
            "absorption_area": area,
        },
        {"continuum": continuum, "ratio": ratio, "depth": depth, "hull_indices": hull},
    )

    if "bands" in data:
        result["details"]["bands"] = _band_areas(x, depth, rows(data, "bands"))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
