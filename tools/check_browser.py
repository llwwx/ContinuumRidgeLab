"""Optional browser smoke test with playwright and Chromium."""

import json
import math
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROMIUM_EXECUTABLE"), args=["--no-sandbox"]
    )
    page = browser.new_page(viewport={"width": 1280, "height": 770})
    page.goto((root / "demo/index.html").as_uri())
    for case, status in [("clean", "PASS"), ("flagged", "REVIEW")]:
        page.locator("#" + case).click()
        data = json.loads((root / "examples" / (case + ".json")).read_text(encoding="utf8"))
        assert page.locator("#status").inner_text() == status
        assert same(
            page.evaluate("(x)=>window.analyze(x)", data),
            json.loads((root / "examples" / (case + ".report.json")).read_text(encoding="utf8")),
        )
    for data, expected in [
        ({"wavelengths": [1, 2], "reflectance": [1e16, 1], "max_depth": 0}, [0, 1]),
        (
            {"wavelengths": [0, 1e200, 2e200], "reflectance": [1, 2e200, 3e200], "max_depth": 0},
            [0, 1, 2],
        ),
    ]:
        page.locator("#input").fill(json.dumps(data))
        page.locator("#run").click()
        assert page.locator("#status").inner_text() == "PASS"
        result = json.loads(page.locator("#output").text_content())
        assert result["details"]["hull_indices"] == expected
        assert all(v == 0 for v in result["details"]["depth"])
        assert "Infinity" not in page.locator("#chart").inner_html()
        assert "NaN" not in page.locator("#chart").inner_html()
    page.locator("#band_area").click()
    expected = json.loads((root / "examples" / "band_area.report.json").read_text(encoding="utf8"))
    source = json.loads((root / "examples" / "band_area.json").read_text(encoding="utf8"))
    assert json.loads(page.locator("#input").input_value()) == source
    assert same(json.loads(page.locator("#output").text_content()), expected)
    assert page.locator("#status").inner_text() == ("PASS" if expected["ok"] else "REVIEW")
    with page.expect_download() as saved:
        page.locator("#download").click()
    assert same(json.loads(saved.value.path().read_text(encoding="utf8")), expected)
    page.locator("#input").fill("{}")
    assert page.locator("#download").is_disabled()
    assert not page.locator("#output").text_content()
    page.locator("#band_area").click()
    page.set_viewport_size({"width": 400, "height": 860})
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    page.locator("#input").fill("{")
    page.locator("#run").click()
    assert page.locator("#status").inner_text() == "INVALID INPUT"
    browser.close()
print("Browser checks passed")
