# ContinuumRidgeLab

[![CI](https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml)

**Measure absorption relative to a piecewise-linear upper hull.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) in a browser. Edit JSON or select a fixture, then inspect the plot and diagnostic JSON. No upload or network required. Use the CLI for large inputs.

![Actual browser demo](assets/browser.png)

## Why

Construct the upper convex envelope on irregular wavelength samples, divide reflectance by interpolated continuum, integrate absorption depth using trapezoids.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
continuumridgelab examples/clean.json
continuumridgelab examples/flagged.json --json
```

Or run without installing: `python continuumridgelab.py examples/clean.json`.

## Input contract

wavelengths strictly increasing in one consistent unit with a finite span, reflectance positive values, max_depth threshold 0..1. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from continuumridgelab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
samples: 3
hull_vertices: 2
peak_depth: 0.09999999999999998
peak_wavelength: 2.0
absorption_area: 0.14999999999999997
exit: 0
```
### Flagged fixture

```text
samples: 3
hull_vertices: 2
peak_depth: 0.5
peak_wavelength: 2.0
absorption_area: 0.75
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Not mineral identification; gap interpolation and continuum endpoints affect results. Depth is dimensionless; area uses input wavelength unit.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
