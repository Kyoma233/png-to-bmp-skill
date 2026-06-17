#!/usr/bin/env python3
"""
Convert PNG to 8-bit RLE8-compressed BMP.

Matches the format of logo.bmp: 8 bpp, BI_RLE8 compression, 256-color palette.
"""
import struct
import sys
from pathlib import Path


def encode_rle8(pixels: bytes, width: int, height: int) -> bytes:
    """RLE8 encode 8-bit pixel data (bottom-up row order for BMP).

    Key constraint: NEVER output absolute mode with len=1 because `00 01`
    at a pair boundary is interpreted as End-Of-Bitmap (EOB), not a 1-byte
    literal. Single pixels are encoded as `01 XX` (encoded mode, count=1).
    """
    out = bytearray()

    for y in range(height - 1, -1, -1):  # BMP stores rows bottom-up
        row = pixels[y * width : (y + 1) * width]
        i = 0
        while i < width:
            # Count run of identical pixels (max 255)
            run_end = i + 1
            while (
                run_end < width
                and run_end - i < 255
                and row[run_end] == row[i]
            ):
                run_end += 1
            run_len = run_end - i

            if run_len >= 2:
                # Encoded mode: <count> <color_index>
                out.append(run_len)
                out.append(row[i])
                i = run_end
            else:
                # Single pixel: use encoded mode with count=1
                # (absolute mode with len=1 would create false EOB marker)
                out.append(1)
                out.append(row[i])
                i += 1

        out.append(0)  # End-Of-Line
        out.append(0)  # (two zero bytes)

    out.append(0)  # End-Of-Bitmap
    out.append(1)  #
    return bytes(out)


def png_to_rle8_bmp(
    input_path: str,
    output_path: str | None = None,
    max_colors: int = 256,
) -> str:
    """Convert a PNG to an 8-bit RLE8-compressed BMP.

    Args:
        input_path: Path to input PNG file.
        output_path: Path for output BMP (default: input with .bmp extension).
        max_colors: Maximum palette colors (default 256).

    Returns:
        Path to the generated BMP file.
    """
    from PIL import Image

    src = Path(input_path)
    if not src.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    dst = Path(output_path or src.with_suffix(".bmp"))

    img = Image.open(src)

    # Handle transparency: composite on white background
    if img.mode == "RGBA":
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[3])
        img = bg
    elif img.mode in ("P", "PA"):
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[3])
        img = bg
    elif img.mode != "RGB":
        img = img.convert("RGB")

    # Quantize to 256 colors (8-bit palette)
    img = img.quantize(colors=max_colors, method=Image.MEDIANCUT)
    width, height = img.size
    pixels = img.tobytes()

    # Encode RLE8
    rle_data = encode_rle8(pixels, width, height)

    # Build BMP palette (BMP stores B,G,R order with 4 bytes per entry)
    palette = img.getpalette()
    pal_bytes = bytearray()
    for i in range(256):
        if i * 3 + 2 < len(palette):
            # Convert RGB to BGRX
            pal_bytes.extend(
                [palette[i * 3 + 2], palette[i * 3 + 1], palette[i * 3], 0]
            )
        else:
            pal_bytes.extend([0, 0, 0, 0])
    pal_data = bytes(pal_bytes)

    # BMP file header (14 bytes) + DIB header (40 bytes) + palette + RLE data
    offset = 14 + 40 + len(pal_data)
    file_size = offset + len(rle_data)

    header = struct.pack(
        "<2sIHHI", b"BM", file_size, 0, 0, offset
    )
    dib = struct.pack(
        "<IiiHHIIiiII",
        40,  # header size (BITMAPINFOHEADER)
        width,  # width
        height,  # height (positive = bottom-up)
        1,  # planes
        8,  # bit count (8 bpp)
        1,  # compression (BI_RLE8)
        len(rle_data),  # image size
        2835,  # x pixels per meter (~72 dpi)
        2835,  # y pixels per meter
        256,  # colors used
        256,  # important colors
    )

    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "wb") as f:
        f.write(header)
        f.write(dib)
        f.write(pal_data)
        f.write(rle_data)

    # Verify the output is readable
    verify = Image.open(dst)
    verify.load()

    return str(dst)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <input.png> [output.bmp]")
        sys.exit(1)

    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    result = png_to_rle8_bmp(src, out)
    size = Path(result).stat().st_size
    print(f"Converted: {result}")
    print(f"Size: {size} bytes ({size / 1024:.1f} KB)")
    print(f"Compression: BI_RLE8 (8 bpp, palette)")
