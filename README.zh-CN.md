# PNG → RLE8 BMP 转换器  中文

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> 一个 **Hermes Agent 技能**，使用 BI_RLE8 压缩将 PNG 图像转换为节省空间的 8 位 BMP 文件。

[🇬🇧 English](README.md) | [🇨🇳 中文](README.zh-CN.md)

---

## 概述

将 PNG 图像转换为紧凑的 8 位 BMP 文件，采用 **RLE8（游程编码）** 压缩——非常适合旧版 Windows 应用、徽标类图像和 UI 截图。支持 RGBA 透明通道处理、256 色调色板量化，生成任何图像查看器都能打开的 `.bmp` 文件。

## 功能特性

- ✅ RGBA 透明度 → 在白色背景上合成
- ✅ 中值切割算法量化至 256 色
- ✅ RLE8 压缩（BI_RLE8，compression=1）
- ✅ 生成任何查看器都能读取的有效 BMP 文件
- ✅ CLI 命令行和 Python API

## 大小对比

| 图像 | 未压缩 (BI_RGB) | RLE8 | 压缩比 |
|------|-----------------|------|--------|
| 320×240 徽标 | 76,800 字节 | ~6,000 字节 | **8%** |
| 654×270 徽标 | 177,120 字节 | 11,858 字节 | **7%** |

## 安装

### 作为 Hermes Agent 技能

```bash
hermes skills install https://github.com/Kyoma233/png-to-bmp-skill/raw/main/SKILL.md
```

或者通过 tap 安装：

```bash
hermes skills tap add Kyoma233/png-to-bmp-skill
hermes skills install Kyoma233/png-to-bmp-skill/png-to-bmp
```

### 独立使用

```bash
pip install Pillow
python scripts/png2bmp.py input.png [output.bmp]
```

## 使用方法

### CLI 命令行

```bash
python scripts/png2bmp.py input.png output.bmp
```

### Python API

```python
from scripts.png2bmp import png_to_rle8_bmp

result = png_to_rle8_bmp("input.png", "output.bmp")
print(f"转换完成: {result}")
```

## 许可证

MIT
