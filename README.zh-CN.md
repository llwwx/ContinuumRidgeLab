<div align="center">

<img src="assets/banner.zh-CN.svg" alt="ContinuumRidgeLab · 在 450 和 600 nm 处插值后的波段积分" width="100%">

**按具名波段计算吸收面积，即使区间端点落在采样点之间也能积分。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

传感器只在 400、500、700 nm 处采样。450 至 600 nm 之间包含多少吸收面积？[调整积分端点](demo/index.html)，可在上包络线不变时查看面积变化。

[查看英文桌面截图](assets/browser.png)

## 一分钟上手 · 在采样点之间截取吸收区间

采样点位于 400、500 和 700 nm。设置 `"bands":[{"id":"visible","start":450,"end":600}]`，仅积分 450 至 600 nm。[演示](demo/index.html) 可点击 **Band area**。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python continuumridgelab.py examples/band_area.json --json
```

[完整输入](examples/band_area.json) · [完整报告](examples/band_area.report.json) · 退出码 `0` · `details.bands`

```json
[{"id": "visible", "area": 56.25, "mean_depth": 0.375}]
```

固定全谱上包络，在区间两端对深度线性插值，再逐段累加截断后的梯形面积。面积沿用波长单位，平均深度为面积除以区间宽度。可提供 1 至 64 个名称唯一、位于采样范围内的区间。允许重叠，各自独立计算。退出码仍由全谱最大深度阈值决定。

<img src="assets/demo.zh-CN.svg" alt="band_area.json 的终端结果及退出码 0" width="100%">

## 为什么用 ContinuumRidgeLab

- 波长间距不均影响积分。
- 吸收深度超限。
- 端点不同改变连续统。

<img src="assets/concept.zh-CN.svg" alt="在 450 和 600 nm 处插值后的波段积分" width="100%">

两端的插值深度均为 0.25。两个梯形面积合计 **18.75 + 37.5 = 56.25 nm**，占总面积的四分之三。全局判定仍依据 500 nm 处的峰值。

## 快速开始

下载仓库后，在浏览器中打开 [demo/index.html](demo/index.html)，可选择内置样例或直接修改输入。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python continuumridgelab.py examples/clean.json
python -m pip install .
continuumridgelab examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
continuumridgelab examples/flagged.json
```

## 工作原理

按波长构造上凸包，计算吸收深度与积分。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "samples": 3,
  "hull_vertices": 2,
  "peak_depth": 0.5,
  "peak_wavelength": 2.0,
  "absorption_area": 0.75
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
continuumridgelab examples/clean.json --json > report.json
```

## 输入与输出

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `wavelengths` | 数组 (3) | 数组 (3) |
| `reflectance` | 数组 (3) | 数组 (3) |
| `max_depth` | `0.2` | `0.2` |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `samples` | `3` | `3` |
| `hull_vertices` | `2` | `2` |
| `peak_depth` | `0.09999999999999998` | `0.5` |
| `peak_wavelength` | `2.0` | `2.0` |
| `absorption_area` | `0.14999999999999997` | `0.75` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
continuumridgelab [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

具体假设和边界条件见下方使用详解。

## 使用详解

### 在显式光谱连续统下度量吸收特征

光谱连续统去除用于分析反射光谱的吸收特征。计算依赖实际波长、包络及插值方式，因此必须可复现。ContinuumRidgeLab 构建分段线性的上凸包络，计算连续统去除结果，并报告最大吸收深度、对应采样波长和梯形积分面积。

| 功能 | 输出 |
|---|---|
| 非均匀波长网格 | 基于实际波长间隔构建上凸包 |
| 连续统去除 | 插值连续统、反射率比值、吸收深度 |
| 光谱诊断 | 峰值深度、峰值波长、吸收面积 |
| 数值可靠性 | 保持凸包端点值；归一化斜率比较降低溢出风险 |
| 本地流程 | Python CLI 与独立交互浏览器示例 |

### 快速开始

### 交互浏览器

[下载源码 ZIP](https://github.com/llwwx/ContinuumRidgeLab/archive/refs/heads/main.zip) 并解压，用现代浏览器打开其中的 `demo/index.html`（GitHub 文件预览不能运行）。切换 **Clean fixture** 或 **Flagged fixture**，编辑 JSON 后点击 **Analyze**，查看曲线并展开 **Diagnostic JSON**。

### Python CLI

Python 3.11+，仅使用标准库。在解压后的仓库目录运行：

```bash
python continuumridgelab.py examples/clean.json
python continuumridgelab.py examples/flagged.json --json
```

若已具备构建工具，也可安装本地源码：

```bash
python -m pip install .
continuumridgelab examples/clean.json --json
```

运行源码或已有 HTML 时，无需联网、API 密钥、GPU 或外部运行时依赖。

### 可复现实例

[干净样例](examples/clean.json) 含 3 个非均匀波长采样点，最大深度阈值为 0.2：

```json
{
  "wavelengths": [1, 2, 4],
  "reflectance": [1, 0.9, 1],
  "max_depth": 0.2
}
```

连续统为 [1, 1, 1]，吸收深度约为 [0, 0.1, 0]。[异常样例](examples/flagged.json) 将中间反射率改为 0.5。

| 样例 | 凸包顶点 | 峰值深度 | 峰值波长 | 吸收面积 | 退出码 |
|---|---:|---:|---:|---:|---:|
| [干净](examples/clean.report.json) | 2 | 0.10 | 2 | 0.15 | 0 |
| [异常](examples/flagged.report.json) | 2 | 0.50 | 2 | 0.75 | 1 |

表中数值为随仓库提供的合成光谱报告实际结果，经适当舍入展示。

### 计算原理与输入约定

- `wavelengths`：至少两个有限、严格递增的数值；单位一致，总跨度有限。
- `reflectance`：与波长数组等长的有限正值数组。
- `max_depth`：0 至 1 的有限数值阈值（含端点）。

在波长－反射率坐标中构建上凸包，线性插值得到各采样点连续统 C。比值为 R/C，最大截取为 1；深度 D = 1 − R/C。峰值对应第一个深度最大采样波长。吸收面积通过相邻梯形积分：

```text
area = Σ ((D[i] + D[i+1]) / 2) × (wavelength[i+1] − wavelength[i])
```

深度无量纲，面积沿用输入波长单位。这是离散光谱积分，不是连续物理吸收带拟合。`--json` 返回 `schema_version`、`ok`、`summary`、`details`，包含凸包索引及各采样数组。退出码 **0** 表示峰值未超过阈值，**1** 表示超阈值，**2** 表示输入有误。

### Python API

```python
import json
from pathlib import Path
from continuumridgelab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

### 科学解读与适用边界

本工具测量相对指定上包络的几何吸收特征，不执行矿物识别、丰度反演、传感器效应校正，也不确定通用吸收阈值。波长范围、光谱间隙与连续统端点影响测量，应仅在波长支持兼容时比较不同光谱。

浏览器最多接受 20,000 个采样点，更长光谱请使用 Python CLI。稳定插值和归一化斜率比较可降低大动态范围的数值故障风险，但浮点计算并非任意精度。

### 开发与验证

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

测试覆盖非均匀网格凸包的全弦线参照、三角吸收示例、端点保留和极端数值范围的斜率比较。[持续集成](.github/workflows/ci.yml) 在 Linux、Windows、macOS 构建并测试安装后的 wheel。可选的浏览器一致性测试见 [tools/check_browser.py](tools/check_browser.py)，需 Playwright/Chromium。

[问题反馈](https://github.com/llwwx/ContinuumRidgeLab/issues) · [贡献指南](CONTRIBUTING.md) · [变更记录](CHANGELOG.md) · [0BSD 许可证](LICENSE)

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
