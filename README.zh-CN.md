# ContinuumRidgeLab · 光谱连续统去除

![真实合成样例结果](assets/demo.svg)

Python 3.11+，纯标准库，无需 GPU 或 API 密钥。本地运行：

```bash
python -m pip install .
continuumridgelab examples/clean.json
continuumridgelab examples/flagged.json --json
```

输出 JSON 中的 summary 是摘要、details 是具体结果；退出码 0 为通过、1 为发现问题、2 为输入有误。示例和实际结果均在 examples/。
输入字段和方法边界见 [英文完整 README](README.md)。测试命令：`python -m unittest discover -s tests -v`。

波长序列必须严格递增且总跨度有限。计算上凸包时对斜率比较做尺度归一化，并保持端点反射率精确值，避免大动态范围时交叉乘积溢出或端点相消。
