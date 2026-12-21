<div align="center">

<h1>ContinuumRidgeLab</h1>

<p><strong>光谱连续统去除与吸收特征分析</strong></p>

<p>吸收深度 · 精确采样端点 · 梯形积分</p>

<p>
  <a href="https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml"><img src="https://github.com/llwwx/ContinuumRidgeLab/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-0BSD-475569?style=flat-square" alt="0BSD license"></a>
  <img src="https://img.shields.io/badge/offline-local%20first-0D9488?style=flat-square" alt="Offline, local first">
</p>

<p><a href="README.md">English</a> · <strong>简体中文</strong> · <a href="https://github.com/llwwx/ContinuumRidgeLab/archive/refs/heads/main.zip">下载源码 ZIP</a> · <a href="examples/">样例数据</a> · <a href="tests/">测试</a></p>



<img src="assets/browser.png" alt="反射光谱与上连续统的真实本地浏览器界面" width="900">
</div>

## 在显式光谱连续统下度量吸收特征

光谱连续统去除用于分析反射光谱的吸收特征。计算依赖实际波长、包络及插值方式，因此必须可复现。ContinuumRidgeLab 构建分段线性的上凸包络，计算连续统去除结果，并报告最大吸收深度、对应采样波长和梯形积分面积。

| 功能 | 输出 |
|---|---|
| 非均匀波长网格 | 基于实际波长间隔构建上凸包 |
| 连续统去除 | 插值连续统、反射率比值、吸收深度 |
| 光谱诊断 | 峰值深度、峰值波长、吸收面积 |
| 数值可靠性 | 保持凸包端点值；归一化斜率比较降低溢出风险 |
| 本地流程 | Python CLI 与独立交互浏览器示例 |

## 快速开始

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

## 可复现实例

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

<img src="assets/demo.svg" alt="合成样例的实际分析结果" width="760">

表中数值为随仓库提供的合成光谱报告实际结果，经适当舍入展示。

## 计算原理与输入约定

- `wavelengths`：至少两个有限、严格递增的数值；单位一致，总跨度有限。
- `reflectance`：与波长数组等长的有限正值数组。
- `max_depth`：0 至 1 的有限数值阈值（含端点）。

在波长－反射率坐标中构建上凸包，线性插值得到各采样点连续统 C。比值为 R/C，最大截取为 1；深度 D = 1 − R/C。峰值对应第一个深度最大采样波长。吸收面积通过相邻梯形积分：

```text
area = Σ ((D[i] + D[i+1]) / 2) × (wavelength[i+1] − wavelength[i])
```

深度无量纲，面积沿用输入波长单位。这是离散光谱积分，不是连续物理吸收带拟合。`--json` 返回 `schema_version`、`ok`、`summary`、`details`，包含凸包索引及各采样数组。退出码 **0** 表示峰值未超过阈值，**1** 表示超阈值，**2** 表示输入有误。

## Python API

```python
import json
from pathlib import Path
from continuumridgelab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## 科学解读与适用边界

本工具测量相对指定上包络的几何吸收特征，不执行矿物识别、丰度反演、传感器效应校正，也不确定通用吸收阈值。波长范围、光谱间隙与连续统端点影响测量，应仅在波长支持兼容时比较不同光谱。

浏览器最多接受 20,000 个采样点，更长光谱请使用 Python CLI。稳定插值和归一化斜率比较可降低大动态范围的数值故障风险，但浮点计算并非任意精度。

## 开发与验证

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

测试覆盖非均匀网格凸包的全弦线参照、三角吸收示例、端点保留和极端数值范围的斜率比较。[持续集成](.github/workflows/ci.yml) 在 Linux、Windows、macOS 构建并测试安装后的 wheel。可选的浏览器一致性测试见 [tools/check_browser.py](tools/check_browser.py)，需 Playwright/Chromium。

[问题反馈](https://github.com/llwwx/ContinuumRidgeLab/issues) · [贡献指南](CONTRIBUTING.md) · [变更记录](CHANGELOG.md) · [0BSD 许可证](LICENSE)
