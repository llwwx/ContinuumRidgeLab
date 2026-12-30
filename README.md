<div align="center">

<img src="assets/banner.svg" alt="ContinuumRidgeLab · Band integral with interpolated depths at 450 and 600 nm" width="100%">

**Integrate absorption across any named wavelength band, even when its edges fall between measured samples.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

The sensor records 400, 500 and 700 nm. How much of the trough lies between 450 and 600 nm? [Move the endpoints](demo/index.html) to see the area change without moving the original hull.

[Open the desktop preview](assets/browser.png)

## One minute · Measure a band between samples

Samples lie at 400, 500 and 700 nm. Request `"bands":[{"id":"visible","start":450,"end":600}]` to integrate only 450–600 nm. The [demo](demo/index.html) includes **Band area**.

Run from the checkout with Python 3.11+. No install needed.

```bash
python continuumridgelab.py examples/band_area.json --json
```

[Input](examples/band_area.json) · [Full report](examples/band_area.report.json) · Exit `0` · `details.bands`

```json
[{"id": "visible", "area": 56.25, "mean_depth": 0.375}]
```

The global upper hull stays fixed. Interpolate depth linearly at the two limits and sum clipped trapezoids. Area has the input wavelength unit, mean depth is area divided by band width. Supply 1–64 uniquely named intervals within the sampled range. Overlaps are allowed and evaluated independently. The existing global peak threshold still determines the exit code.

<img src="assets/demo.svg" alt="band_area.json · ContinuumRidgeLab terminal output and exit 0" width="100%">

## Why ContinuumRidgeLab?

- An uneven wavelength grid biases integration.
- A deep absorption crosses the limit.
- Different endpoints change the continuum.

<img src="assets/concept.svg" alt="Band integral with interpolated depths at 450 and 600 nm" width="100%">

Both clipped edges have depth 0.25. The trapezoids contribute **18.75 + 37.5 = 56.25 nm**, three quarters of the total. The peak at 500 nm still sets the global check.

## Quick start

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python continuumridgelab.py examples/clean.json
python -m pip install .
continuumridgelab examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
continuumridgelab examples/flagged.json
```

## How it works

Measure absorption relative to a piecewise-linear upper hull.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from continuumridgelab import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["reflectance"][1] = 0.5
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "samples": 3,
  "hull_vertices": 2,
  "peak_depth": 0.5,
  "peak_wavelength": 2.0,
  "absorption_area": 0.75
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
continuumridgelab examples/clean.json --json > report.json
```

## Input and output

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `wavelengths` | array (3) | array (3) |
| `reflectance` | array (3) | array (3) |
| `max_depth` | `0.2` | `0.2` |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `samples` | `3` | `3` |
| `hull_vertices` | `2` | `2` |
| `peak_depth` | `0.09999999999999998` | `0.5` |
| `peak_wavelength` | `2.0` | `2.0` |
| `absorption_area` | `0.14999999999999997` | `0.75` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
continuumridgelab [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

The field guide below describes the assumptions and edge cases for this calculation.

## Field guide

### Measure absorption against an explicit spectral continuum

Continuum removal is useful for inspecting reflectance absorption features, but the chosen wavelengths, envelope and interpolation must be reproducible. ContinuumRidgeLab builds a piecewise-linear upper convex envelope, removes it and reports the deepest sample and trapezoidal absorption area.

| Feature | Output |
|---|---|
| Irregular wavelength grid | Upper hull computed on actual wavelength spacing |
| Continuum removal | Interpolated continuum, reflectance ratio and absorption depth |
| Spectral diagnostics | Peak depth, peak wavelength, integrated absorption area |
| Reliability | Exact hull endpoints and overflow-resistant slope comparison |
| Local workflow | Python CLI and a standalone interactive browser demo |

### Quick start

### Interactive browser

[Download ZIP](https://github.com/llwwx/ContinuumRidgeLab/archive/refs/heads/main.zip) and extract it. Open the extracted `demo/index.html` in a modern browser (GitHub's preview is source code). Select **Clean fixture** or **Flagged fixture**, edit JSON and click **Analyze**. Inspect the plot and expand **Diagnostic JSON**.

### Python CLI

Python 3.11+, standard library only. In the extracted repository directory:

```bash
python continuumridgelab.py examples/clean.json
python continuumridgelab.py examples/flagged.json --json
```

Optional local installation when build tools are available:

```bash
python -m pip install .
continuumridgelab examples/clean.json --json
```

No network, API key, GPU or external library is needed when running the source or existing HTML.

### Worked example

The [clean sample](examples/clean.json) uses three unevenly spaced wavelength samples and a peak-depth threshold of 0.2:

```json
{
  "wavelengths": [1, 2, 4],
  "reflectance": [1, 0.9, 1],
  "max_depth": 0.2
}
```

The continuum is [1, 1, 1], and depth is approximately [0, 0.1, 0]. The [flagged sample](examples/flagged.json) replaces the middle reflectance by 0.5.

| Fixture | Hull vertices | Peak depth | Peak wavelength | Absorption area | Exit |
|---|---:|---:|---:|---:|---:|
| [Clean](examples/clean.report.json) | 2 | 0.10 | 2 | 0.15 | 0 |
| [Flagged](examples/flagged.report.json) | 2 | 0.50 | 2 | 0.75 | 1 |

Displayed numbers are rounded from actual bundled reports on synthetic spectra.

### Computation and input contract

- `wavelengths`: at least two finite, strictly increasing numbers in one consistent unit; the total span must be finite.
- `reflectance`: same-length array of finite positive values.
- `max_depth`: finite threshold between 0 and 1 inclusive.

Construct the upper convex hull of the wavelength–reflectance points, then linearly interpolate the continuum C at each sample. The ratio is R/C, capped at 1; depth D = 1 − R/C. The peak is the first sampled wavelength of maximum depth. Area is the sum of adjacent trapezoids:

```text
area = Σ ((D[i] + D[i+1]) / 2) × (wavelength[i+1] − wavelength[i])
```

Depth is dimensionless; area inherits the wavelength unit. This is sampled-spectrum integration, not a continuous physical band fit. CLI `--json` returns `schema_version`, `ok`, `summary`, `details` including all hull indices and sample arrays. Exit code **0** means peak depth is within the specified threshold, **1** means it exceeds the threshold, **2** means invalid input.

### Python API

```python
import json
from pathlib import Path
from continuumridgelab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

### Scientific interpretation and limits

The tool measures a geometric absorption feature relative to the chosen envelope. It does not identify minerals, estimate abundance, correct sensor effects or establish a universal absorption threshold. Wavelength range, spectral gaps and continuum endpoints affect results; compare spectra on compatible wavelength support.

The browser demo accepts up to 20,000 samples. Use the Python CLI for longer spectra. The stable interpolation and normalized slope comparison reduce numerical failure at large dynamic ranges, but floating-point calculations are not arbitrary precision.

### Development and validation

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

Tests include irregular-grid hull/chord oracle comparison, the triangular absorption example, endpoint preservation and extreme-range slope comparison. [CI](.github/workflows/ci.yml) builds and tests installed wheels on Linux, Windows and macOS. An optional local Chromium parity check is in [tools/check_browser.py](tools/check_browser.py) (requires Playwright/Chromium).

[Issues](https://github.com/llwwx/ContinuumRidgeLab/issues) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [0BSD license](LICENSE)

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
