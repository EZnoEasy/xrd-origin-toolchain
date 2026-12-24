**简体中文** · [English](README.en.md)

# Bruker RAW XRD → Origin 自动化工具链

把 Bruker RAW（V3/V4）XRD 原始文件直接变成 **2θ/相对强度表格** 和 **Nature 风格 Y 偏移堆积图**——面向材料实验室的零配置工具链。

![tests](https://img.shields.io/badge/tests-5%20passing-brightgreen)
![python](https://img.shields.io/badge/python-3.8%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

## 解决的真实问题

Bruker XRD 导出的 `.raw` 是私有二进制格式，常规做法要么开原厂软件手工导出，要么自己写脚本。科研场景里反复出现三个痛点：

1. **格式黑箱**：offset 硬编码、缺少官方文档，换一台仪器步长参数就可能读错；
2. **重复劳动**：每个样品都要手动导出 CSV、再进 Origin 调 Y 偏移、配色、末端标注；
3. **依赖过重**：常见解析脚本依赖 NumPy，而实验室日常电脑未必装了科学计算栈。

本工具链把这条流程压缩成一次拖拽操作。

## 核心能力

| 能力 | 实现 |
|---|---|
| RAW V3/V4 解析 | `raw_core.py`，纯标准库，输出 2θ、强度、电压、波长、样品名等元数据 |
| 步长自适应 | 优先读 offset 888 的 float64，异常时回退到 0.01637 默认值 |
| 数据区重同步 | 尾部首个 float32 强度不合理时，向前扫描 400 字节寻找有效起点 |
| 相对强度归一化 | 以最强峰为 100%，直接输出可作图数据 |
| 一键出表格 | 拖 `.raw` 到 bat 脚本 → 同目录生成 CSV + XLSX（CSV 输出 2θ 与相对强度两列） |
| 一键出论文图 | 多个 `.raw` 拖入 → Origin 自动 Y 偏移堆积、配色、保存可编辑 `.opju` 工程 |

## 设计与可复现性

- **零依赖核心**：`raw_core.py` 只用 Python 标准库（`linspace`/`array`/`max` 等需求全部由标准库完成），任何 Python 3.8+ 环境直接可用。导出 CSV/XLSX 的脚本保留可选依赖 `openpyxl`。
- **可复现测试**：`tests/test_raw_core.py` 用 `synthesize_raw()` 生成带已知高斯峰的合成 RAW 文件，无需真实仪器数据即可验证解析精度与元数据提取。
- **防御性解析**：对步长、起始角、采样点数、强度范围做合理性校验，遇到损坏文件给出明确异常而非静默输出错误曲线。

## 快速开始

```python
from raw_core import parse_raw

angles, intensities, meta = parse_raw('sample.raw')
print(meta['num_points'], meta['step'], meta['wavelength'])
```

运行测试（无需第三方包）：
```bash
python -m unittest discover -s tests -v
# 或直接运行
python tests/test_raw_core.py
```

Windows 拖拽用法：
- 把 `.raw` 拖到 `拖入RAW出表格.bat`：生成 CSV（以及安装 `openpyxl` 时的 XLSX）数据表；
- 把一个或多个 `.raw` 拖到 `拖入RAW到Origin出图.bat`：自动调用本机 Origin Pro 绘制 Y 偏移堆积图并保存 `.opju`（需安装 Origin 自带的 `originpro` 包）。

## 文件说明

| 文件 | 用途 |
|---|---|
| `raw_core.py` | 零依赖解析核心，可被其他项目直接 import |
| `raw_to_table.py` | 表格导出脚本（可选 `openpyxl` 输出 XLSX） |
| `raw_to_origin.py` | Origin 自动绘图脚本（依赖 `originpro`） |
| `tests/test_raw_core.py` | 基于合成 RAW 的单元测试 |
| `拖入RAW出表格.bat` | 拖拽入口：RAW → CSV / XLSX |
| `拖入RAW到Origin出图.bat` | 拖拽入口：RAW → Origin 堆积图 |

## License
MIT © 2026 EZnoEasy
