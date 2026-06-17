---
name: png-to-bmp
description: "Use when converting PNG images to 8-bit RLE8-compressed BMP files. Handles transparency, quantizes to 256 colors, produces files compatible with legacy apps."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [png, bmp, image, conversion, rle8, compression, windows-bitmap]
    related_skills: []
---

# PNG → RLE8 BMP Converter

## Overview

Converts PNG images to space-efficient 8-bit BMP files using **BI_RLE8** (Run-Length Encoding) compression — the same format used by the compact `logo.bmp` reference file. The script:

1. Handles **RGBA transparency** by compositing onto a white background
2. Quantizes to a **256-color palette** (8 bpp) using median cut
3. Encodes pixel data with **RLE8 compression** (BI_RLE8, compression=1)
4. Produces a fully valid BMP that any standard image viewer can open

## When to Use

- You have a PNG and need a smaller BMP file (RLE8 compresses large solid-color areas ~90%)
- You need BMP files compatible with legacy Windows apps that expect 8-bit palette + RLE8
- You want the smallest possible BMP while keeping the palette format
- **Do NOT use** for photorealistic images with many gradients — RLE8 performs poorly on them

## Usage

### From Hermes Agent (via skill)

```python
from PIL import Image
result = png_to_rle8_bmp("input.png", "output.bmp")
```

Or give the user the file path and let them inspect it.

### CLI (standalone)

```bash
python scripts/png2bmp.py input.png [output.bmp]
```

If `output.bmp` is omitted, it replaces the `.png` extension with `.bmp`.

## How It Works

### Step-by-step

| Step | What happens |
|------|-------------|
| 1. Open PNG | Reads via Pillow, detects mode (RGBA, P, RGB, etc.) |
| 2. Alpha fix | If RGBA, composites on white so translucent areas become opaque white |
| 3. Quantize | Converts truecolor → 8-bit palette (median-cut, 256 colors max) |
| 4. RLE8 encode | Encodes rows bottom-up (BMP convention) with run-length + absolute modes |
| 5. Write BMP | Builds BITMAPFILEHEADER + BITMAPINFOHEADER + 256-entry BGRX palette + RLE data |

### RLE8 Encoding Details

The encoder handles the `00 01` ambiguity correctly:

- **`00 01`** at a pair boundary = End-Of-Bitmap (reserved control code)
- A **single pixel** is encoded as `01 XX` (encoded mode, count=1) — NOT as absolute mode `00 01 XX`
- Only multi-pixel literal sequences (2+ unique pixels) use absolute mode `00 <len> <data>`
- Runs of 2+ identical pixels use encoded mode `<count> <color>`

### Compression Ratio

Typical results for logo-type images with solid backgrounds:

| Image | Uncompressed (BI_RGB) | RLE8 | Ratio |
|-------|----------------------|------|-------|
| Frame 27 (320×240, logo) | 76,800 bytes | ~6,000 bytes | **8%** |
| logo.bmp (654×270) | 177,120 bytes | 11,858 bytes | **7%** |

## Common Pitfalls

1. **Absolute mode len=1 creates false EOB.** The sequence `00 01` at a pair boundary is always interpreted as End-Of-Bitmap. The encoder avoids this by encoding single pixels as `01 XX` (encoded mode, count=1).

2. **Pillow cannot save RLE8 BMP natively.** Pillow's `Image.save('bmp', compression=1)` silently ignores the compression parameter and saves BI_RGB. You must write the BMP manually.

3. **RLE8 only works with 8-bit palette images.** You cannot use 24-bit or 32-bit BMPs with RLE8 compression. The input is always quantized to 256 colors.

4. **Don't expect good compression on photos.** RLE8 works well on images with large uniform areas (logos, diagrams, UI screenshots). Photographs with continuous-tone gradients will compress poorly or even become larger.

## Verification Checklist

- [ ] Output file opens correctly in Windows Paint / Photos / IrfanView
- [ ] Pillow can `Image.open()` and `.load()` the output without errors
- [ ] Pixel-level comparison shows 0 mismatches with the quantized original
- [ ] `file` command reports: `PC bitmap, Windows 3.x format, ... x 8, 1 compression`
- [ ] File header has `compression = 1` (BI_RLE8) in the DIB header

## One-Shot Recipe

```bash
# Convert Frame 27.png and verify
python ~/.hermes/skills/png-to-bmp/scripts/png2bmp.py "Frame 27.png" "output.bmp"
python -c "from PIL import Image; im=Image.open('output.bmp'); im.load(); print('OK:', im.size, im.mode)"
file output.bmp
```
