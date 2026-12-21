<div align="center">

<h1>ContinuumRidgeLab</h1>

<p><strong>Inspect upper-hull continuum removal on real wavelength grids</strong></p>

<p>Absorption depth · exact sample endpoints · trapezoidal integration</p>

<p>
  <a href="https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml"><img src="https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-0BSD-475569?style=flat-square" alt="0BSD license"></a>
  <img src="https://img.shields.io/badge/offline-local%20first-0D9488?style=flat-square" alt="Offline, local first">
</p>

<p><strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="https://github.com/llwwx/ContinuumRidgeLab/archive/refs/heads/main.zip">Download ZIP</a> · <a href="examples/">Example data</a> · <a href="tests/">Tests</a></p>



<img src="assets/browser.png" alt="Actual local browser view of reflectance and the upper continuum" width="900">
</div>

## Measure absorption against an explicit spectral continuum

Continuum removal is useful for inspecting reflectance absorption features, but the chosen wavelengths, envelope and interpolation must be reproducible. ContinuumRidgeLab builds a piecewise-linear upper convex envelope, removes it and reports the deepest sample and trapezoidal absorption area.

| Feature | Output |
|---|---|
| Irregular wavelength grid | Upper hull computed on actual wavelength spacing |
| Continuum removal | Interpolated continuum, reflectance ratio and absorption depth |
| Spectral diagnostics | Peak depth, peak wavelength, integrated absorption area |
| Reliability | Exact hull endpoints and overflow-resistant slope comparison |
| Local workflow | Python CLI and a standalone interactive browser demo |

## Quick start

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

## Worked example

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

<img src="assets/demo.svg" alt="Actual fixture result summary" width="760">

Displayed numbers are rounded from actual bundled reports on synthetic spectra.

## Computation and input contract

- `wavelengths`: at least two finite, strictly increasing numbers in one consistent unit; the total span must be finite.
- `reflectance`: same-length array of finite positive values.
- `max_depth`: finite threshold between 0 and 1 inclusive.

Construct the upper convex hull of the wavelength–reflectance points, then linearly interpolate the continuum C at each sample. The ratio is R/C, capped at 1; depth D = 1 − R/C. The peak is the first sampled wavelength of maximum depth. Area is the sum of adjacent trapezoids:

```text
area = Σ ((D[i] + D[i+1]) / 2) × (wavelength[i+1] − wavelength[i])
```

Depth is dimensionless; area inherits the wavelength unit. This is sampled-spectrum integration, not a continuous physical band fit. CLI `--json` returns `schema_version`, `ok`, `summary`, `details` including all hull indices and sample arrays. Exit code **0** means peak depth is within the specified threshold, **1** means it exceeds the threshold, **2** means invalid input.

## Python API

```python
import json
from pathlib import Path
from continuumridgelab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Scientific interpretation and limits

The tool measures a geometric absorption feature relative to the chosen envelope. It does not identify minerals, estimate abundance, correct sensor effects or establish a universal absorption threshold. Wavelength range, spectral gaps and continuum endpoints affect results; compare spectra on compatible wavelength support.

The browser demo accepts up to 20,000 samples. Use the Python CLI for longer spectra. The stable interpolation and normalized slope comparison reduce numerical failure at large dynamic ranges, but floating-point calculations are not arbitrary precision.

## Development and validation

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

Tests include irregular-grid hull/chord oracle comparison, the triangular absorption example, endpoint preservation and extreme-range slope comparison. [CI](.github/workflows/ci.yml) builds and tests installed wheels on Linux, Windows and macOS. An optional local Chromium parity check is in [tools/check_browser.py](tools/check_browser.py) (requires Playwright/Chromium).

[Issues](https://github.com/llwwx/ContinuumRidgeLab/issues) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [0BSD license](LICENSE)
