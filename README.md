# Bruker RAW XRD → Origin 自动化工具链

把 Bruker RAW（V3/V4）XRD 原始文件直接变成 **2θ/相对强度表格** 和 **Nature 风格 Y 偏移堆积图**——一个面向材料实验室的零配置工具链。

![tests](https://img.shields.io/badge/tests-5%20passing-brightgreen)
![python](https://img.shields.io/badge/python-3.8%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

## 解决的真实问题

Bruker XRD 导出的 `.raw` 是私有二进制格式，常规做法要么开原厂软件手工导出，要么自己写脚本。科研场景里反复出现三个痛点：

1. **格式黑箱**：offset 硬编码、无官方文档，换一台仪器步长参数就可能读错；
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
| 一键出表格 | 拖 `.raw` 到 bat 脚本 → 同目录生成 CSV + XLSX |
| 一键出论文图 | 多个 `.raw` 拖入 → Origin 自动 Y 偏移堆积、配色、末端标注、保存 `.opju` |

## 技术创新点

- **零依赖重构**：把原脚本中 NumPy 承担的全部工作（`linspace`/`array`/`max`）替换为标准库实现。这是有意的设计取舍——拖拽工具不该要求用户先配置科学计算环境。
- **可复现测试**：`tests/test_raw_core.py` 用 `synthesize_raw()` 在内存里生成带已知高斯峰的合成 RAW 文件，无需真实仪器数据即可验证解析精度与元数据提取。这让解析逻辑可被第三方独立验证，也是本项目对开源社区的方法论贡献。
- **防御性解析**：对步长、起始角、采样点数、强度范围全部做合理性校验，坏文件给出明确错误而非静默产出错误数据。

## 快速开始

```bash
# 零依赖核心：直接 import，无需 pip install
from raw_core import parse_raw
angles, intensities, meta = parse_raw('sample.raw')

# 运行测试（无需任何第三方包）
python -m unittest discover -s tests -v
```

Windows 图形用法：把 `.raw` 拖到 `拖入RAW出表格.bat` 上即生成表格；把多个 `.raw` 拖到 `拖入RAW到Origin出图.bat` 上即生成论文级堆积图（此路径需要本机装 Origin Pro 与 `originpro` 包）。

## 文件说明

| 文件 | 用途 |
|---|---|
| `raw_core.py` | 零依赖解析核心，可被其他项目复用 |
| `raw_to_table.py` | 原表格脚本（NumPy 版，保留兼容） |
| `raw_to_origin.py` | 原 Origin 出图脚本 |
| `tests/test_raw_core.py` | 合成数据单元测试 |
| `拖入RAW出表格.bat` | 拖拽入口：RAW → CSV/XLSX |
| `拖入RAW到Origin出图.bat` | 拖拽入口：RAW → Origin 堆积图 |

## 个人贡献声明

本项目由 EZnoEasy 独立设计并实现：逆向分析 Bruker RAW V3/V4 二进制布局、实现解析与数据重同步算法、设计拖拽式交互流程、完成零依赖核心重构与合成数据测试体系。

## 许可

MIT © 2026 EZnoEasy
