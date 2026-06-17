# PNG → RLE8 BMP Converter

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> A **Hermes Agent skill** that converts PNG images to space-efficient 8-bit BMP files using BI_RLE8 compression.

[🇬🇧 English](README.md) | [🇨🇳 中文](README.zh-CN.md)

---

## Overview

Converts PNG images to compact 8-bit BMP files with **RLE8 (Run-Length Encoding)** compression — ideal for legacy Windows apps, logo-type images, and UI screenshots. Handles RGBA transparency, quantizes to 256 colors, and produces standard `.bmp` files that any image viewer can open.

## Features

- ✅ RGBA transparency → composites on white background
- ✅ Median-cut quantization to 256 colors
- ✅ RLE8 compression (BI_RLE8, compression=1)
- ✅ Produces valid BMP files readable by any viewer
- ✅ CLI and Python API

## Size Comparison

| Image | Uncompressed (BI_RGB) | RLE8 | Ratio |
|-------|----------------------|------|-------|
| 320×240 logo | 76,800 bytes | ~6,000 bytes | **8%** |
| 654×270 logo | 177,120 bytes | 11,858 bytes | **7%** |

## Installation

### As a Hermes Agent skill

```bash
hermes skills install https://github.com/Kyoma233/png-to-bmp-skill/raw/main/SKILL.md
```

Or via tap:

```bash
hermes skills tap add Kyoma233/png-to-bmp-skill
hermes skills install Kyoma233/png-to-bmp-skill/png-to-bmp
```

### Standalone

```bash
pip install Pillow
python scripts/png2bmp.py input.png [output.bmp]
```

## Usage

### CLI

```bash
python scripts/png2bmp.py input.png output.bmp
```

### Python API

```python
from scripts.png2bmp import png_to_rle8_bmp

result = png_to_rle8_bmp("input.png", "output.bmp")
print(f"Converted: {result}")
```

## License

MIT
