[简体中文](README.md) · **English**

# Bruker RAW XRD → Origin Automated Toolchain

Turn Bruker RAW (V3/V4) X-ray diffraction files directly into **2θ / relative-intensity tables** and **Origin Y-offset stacked plots** — a drag-and-drop toolchain for materials laboratories.

![tests](https://img.shields.io/badge/tests-5%20passing-brightgreen)
![python](https://img.shields.io/badge/python-3.8%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

## Problem Statement

Bruker `.raw` files use a proprietary binary format. Exporting them typically requires opening vendor software manually or maintaining fragile scripts. Three recurring lab pain points motivate this project:

1. **Binary opacity**: hardcoded offsets and missing official documentation make step-size parsing fragile across instruments.
2. **Repetitive plotting**: exporting CSVs and manually setting Y-offsets, colors and labels in Origin for every sample batch is slow.
3. **Heavy dependencies**: many parsers require NumPy, which is not always installed on shared lab PCs.

This toolchain compresses the workflow into a single file drag-and-drop.

## Core Capabilities

| Feature | Implementation |
|---|---|
| RAW V3/V4 parsing | `raw_core.py` in pure standard-library Python, returning 2θ, intensity and metadata (voltage, wavelength, sample ID, etc.) |
| Adaptive step size | Reads float64 at offset 888 first, falling back to `0.01637` when implausible |
| Data-block resync | When the first float32 intensity at the tail is out of range, scans up to 400 bytes for a plausible intensity start |
| Relative normalization | Normalizes intensities to the strongest peak = 100% |
| One-step table export | Drag `.raw` onto `.bat` → CSV (plus XLSX when `openpyxl` is available) in the source folder (CSV contains 2θ and relative intensity columns) |
| One-step Origin plot | Drag multiple `.raw` files → automatic Y-offset stacking and color cycling in Origin, saved as an editable `.opju` project |

## Design & Reproducibility

- **Zero-dependency parser core**: `raw_core.py` uses only the Python standard library (`math`, `struct`, etc.), so it runs on any Python 3.8+ installation without a scientific stack.
- **Synthetic unit tests**: `tests/test_raw_core.py` generates synthetic RAW files with known Gaussian peaks via `synthesize_raw()`, verifying angle/intensity accuracy and metadata extraction without real instrument files.
- **Defensive parsing**: Step size, start angle, point count and intensity ranges are validated; corrupted files raise explicit errors instead of silently producing wrong curves.

## Quick Start

```python
from raw_core import parse_raw

angles, intensities, meta = parse_raw('sample.raw')
print(meta['num_points'], meta['step'], meta['wavelength'])
```

Run tests (no third-party packages needed):
```bash
python -m unittest discover -s tests -v
# or directly
python tests/test_raw_core.py
```

Windows drag-and-drop usage:
- Drop `.raw` files onto `拖入RAW出表格.bat` to export CSV (and XLSX if `openpyxl` is installed).
- Drop one or more `.raw` files onto `拖入RAW到Origin出图.bat` to plot Y-offset stacks in a local Origin Pro installation and save an `.opju` project (requires the `originpro` package shipped with Origin Pro).

## Repository Layout

| File | Purpose |
|---|---|
| `raw_core.py` | Zero-dependency parser core, importable by other projects |
| `raw_to_table.py` | Table export script (optional `openpyxl` for XLSX) |
| `raw_to_origin.py` | Origin plotting script (requires `originpro`) |
| `tests/test_raw_core.py` | Unit tests on synthetic RAW fixtures |
| `拖入RAW出表格.bat` | Drag-and-drop entry: RAW → CSV / XLSX |
| `拖入RAW到Origin出图.bat` | Drag-and-drop entry: RAW → Origin stack plot |

## License
MIT © 2026 EZnoEasy
