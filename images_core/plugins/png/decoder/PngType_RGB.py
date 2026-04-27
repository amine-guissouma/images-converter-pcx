from typing import List, Tuple
import struct
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import (InvalidImageFormatError,TooManyColorsError,ImageProcessNotImplementedError)
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.RGB)
class PngType_RGB(BaseImageDecoder):

    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        width, height, pixels, palette = PngType_RGB._decode(data, force)
        return PCXImage(width=width, height=height, pixels=pixels, palette=palette)

    @staticmethod
    def _decode(data: bytes, force: bool):
        width, height = PngType_RGB._parse_header(data)
        idat = PngType_RGB._parse_chunks(data)
        raw = PngType_RGB._decompress_idat(idat)
        pixels, palette = PngType_RGB._decode_scanlines(raw, width, height, force)
        return width, height, pixels, palette

    # =========================================================
    # HEADER
    # =========================================================
    @staticmethod
    def _parse_header(data: bytes) -> Tuple[int, int]:
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError("Not a PNG file")

        offset = 8
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]

        if chunk_type != b'IHDR':
            raise InvalidImageFormatError("Missing IHDR")

        ihdr = data[offset + 8:offset + 8 + length]
        width, height, bit_depth, color_type, *_ = struct.unpack(">IIBBBBB", ihdr)

        if color_type != 2 or bit_depth != 8:
            raise InvalidImageFormatError("Only RGB 8-bit PNG supported")

        return width, height

    # =========================================================
    # CHUNKS
    # =========================================================
    @staticmethod
    def _parse_chunks(data: bytes) -> bytes:
        chunks = []
        offset = 8

        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]

            if chunk_type == b"IDAT":
                chunks.append(data[offset + 8:offset + 8 + length])

            offset += 12 + length

        if not chunks:
            raise InvalidImageFormatError("No IDAT chunks found")

        return b"".join(chunks)

    # =========================================================
    # DECOMPRESSION
    # =========================================================
    @staticmethod
    def _decompress_idat(idat: bytes) -> bytes:
        try:
            return zlib.decompress(idat)
        except zlib.error as e:
            raise InvalidImageFormatError(f"Zlib error: {e}")

    # =========================================================
    # FILTER ENGINE (identique RGBA mais bpp=3)
    # =========================================================
    @staticmethod
    def _apply_filter(filter_type: int, row: memoryview, prev_row: bytearray, bpp: int) -> bytearray:
        result = bytearray(len(row))

        for i in range(len(row)):
            left = result[i - bpp] if i >= bpp else 0
            up = prev_row[i] if prev_row else 0
            up_left = prev_row[i - bpp] if (prev_row and i >= bpp) else 0

            if filter_type == 0:
                val = row[i]

            elif filter_type == 1:  # Sub
                val = (row[i] + left) & 0xFF

            elif filter_type == 2:  # Up
                val = (row[i] + up) & 0xFF

            elif filter_type == 3:  # Average
                val = (row[i] + ((left + up) // 2)) & 0xFF

            elif filter_type == 4:  # Paeth
                p = left + up - up_left
                pa = abs(p - left)
                pb = abs(p - up)
                pc = abs(p - up_left)

                if pa <= pb and pa <= pc:
                    pr = left
                elif pb <= pc:
                    pr = up
                else:
                    pr = up_left

                val = (row[i] + pr) & 0xFF

            else:
                raise ImageProcessNotImplementedError(
                    message=f"Unsupported PNG filter {filter_type}"
                )

            result[i] = val

        return result

    # =========================================================
    # SCANLINES + PALETTE
    # =========================================================
    @staticmethod
    def _decode_scanlines(
        raw: bytes,
        width: int,
        height: int,
        force: bool
    ) -> Tuple[List[int], Palette]:

        stride = width * 3 + 1
        mv = memoryview(raw)

        palette_map: dict[int, int] = {}
        indexed_pixels: List[int] = []

        color_count = 0
        prev_row = None

        for y in range(height):
            row_start = y * stride
            filter_type = mv[row_start]

            raw_row = mv[row_start + 1: row_start + 1 + width * 3]

            row = PngType_RGB._apply_filter( filter_type, raw_row, prev_row, bpp=3)

            prev_row = row

            for i in range(0, width * 3, 3):
                r = row[i] << 16
                g = row[i + 1] << 8
                b = row[i + 2]

                key = r | g | b

                idx = palette_map.get(key)

                if idx is None:
                    if color_count >= 256 and force:
                        idx = 255
                    else:
                        idx = color_count

                    palette_map[key] = idx
                    color_count += 1

                indexed_pixels.append(idx)

        if color_count > 256:
            if not force:
                raise TooManyColorsError(color_count, PngEncoding.RGB.value)

        palette = PngType_RGB._get_palette(palette_map)

        return indexed_pixels, palette

    @staticmethod
    def _get_palette(palette_map: dict[int, int]) -> Palette:
        return Palette(
            colors=[
                PngType_RGB._get_color(k)
                for k, _ in sorted(palette_map.items(), key=lambda x: x[1])
            ]
        )

    @staticmethod
    def _get_color(data: int) -> Color:
        return Color(
            r=(data >> 16) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=data & 0xFF,
        )