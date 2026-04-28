from typing import Tuple, List
import struct
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import (
    InvalidImageFormatError,
    TooManyColorsError,
    ImageProcessNotImplementedError
)
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.RGBA)
class PngType_RGBA(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_RGBA._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):
        width, height = PngType_RGBA._parse_header(data)
        idat = PngType_RGBA._parse_chunks(data)
        raw = zlib.decompress(idat)

        pixels, palette = PngType_RGBA._decode_scanlines(raw, width, height, force)

        return width, height, pixels, palette

    # =========================================================
    # HEADER
    # =========================================================
    @staticmethod
    def _parse_header(data: bytes) -> Tuple[int, int]:
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise InvalidImageFormatError("Not a PNG file")

        length = struct.unpack(">I", data[8:12])[0]

        if data[12:16] != b'IHDR':
            raise InvalidImageFormatError("Missing IHDR")

        ihdr = data[16:16 + length]

        width, height, bit_depth, color_type, *_ = struct.unpack(
            ">IIBBBBB", ihdr
        )

        if color_type != 6 or bit_depth != 8:
            raise InvalidImageFormatError("Only RGBA 8-bit PNG supported")

        return width, height

    # =========================================================
    # CHUNKS
    # =========================================================
    @staticmethod
    def _parse_chunks(data: bytes) -> bytes:
        offset = 8
        out = bytearray()

        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]

            chunk_data_start = offset + 8
            chunk_data_end = chunk_data_start + length

            crc_expected = struct.unpack(">I", data[chunk_data_end:chunk_data_end + 4])[0]

            # CRC check (sécurité)
            crc_actual = zlib.crc32(data[offset + 4:chunk_data_end]) & 0xffffffff

            if crc_expected != crc_actual:
                raise InvalidImageFormatError("CRC mismatch")

            if chunk_type == b"IDAT":
                out.extend(data[chunk_data_start:chunk_data_end])

            if chunk_type == b"IEND":
                break

            offset += length + 12

        if not out:
            raise InvalidImageFormatError("No IDAT chunks found")

        return bytes(out)

    # =========================================================
    # SCANLINES
    # =========================================================
    @staticmethod
    def _decode_scanlines( raw: bytes, width: int, height: int, force: bool) -> Tuple[List[int], Palette]:

        expected_size = height * (1 + width * 4)
        if len(raw) < expected_size:
            raise InvalidImageFormatError("Corrupted scanline data")

        mv = memoryview(raw)

        palette_map: dict[int, int] = {}
        pixels: List[int] = []

        color_count = 0
        prev = bytearray(width * 4)

        pm_get = palette_map.get
        pm_set = palette_map.__setitem__
        pixels_append = pixels.append

        i = 0

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + width * 4]
            i += width * 4

            out = PngType_RGBA._apply_filter(filter_type, prev, row, width)
            prev = out

            for p in range(0, width * 4, 4):

                r = out[p]
                g = out[p + 1]
                b = out[p + 2]
                a = out[p + 3]

                # Flatten alpha → fond blanc
                fr = (r * a + 255 * (255 - a)) // 255
                fg = (g * a + 255 * (255 - a)) // 255
                fb = (b * a + 255 * (255 - a)) // 255

                key = (fr << 16) | (fg << 8) | fb

                idx = pm_get(key)

                if idx is None:
                    if color_count >= 256 and force:
                        idx = 255
                    else:
                        idx = color_count
                        pm_set(key, idx)
                        color_count += 1

                pixels_append(idx)

        if color_count > 256 and not force:
            raise TooManyColorsError(color_count, PngEncoding.RGBA.value)

        palette = PngType_RGBA._get_palette(palette_map)

        return pixels, palette

    # =========================================================
    # FILTERS
    # =========================================================
    @staticmethod
    def _apply_filter(filter_type: int, prev: bytearray, row: memoryview, width: int) -> bytearray:
        out = bytearray(width * 4)

        if filter_type == 0:
            out[:] = row

        elif filter_type == 1:  # Sub
            for x in range(width * 4):
                left = out[x - 4] if x >= 4 else 0
                out[x] = (row[x] + left) & 0xFF

        elif filter_type == 2:  # Up
            for x in range(width * 4):
                out[x] = (row[x] + prev[x]) & 0xFF

        elif filter_type == 3:  # Avg
            for x in range(width * 4):
                left = out[x - 4] if x >= 4 else 0
                up = prev[x]
                out[x] = (row[x] + ((left + up) >> 1)) & 0xFF

        elif filter_type == 4:  # Paeth
            for x in range(width * 4):
                left = out[x - 4] if x >= 4 else 0
                up = prev[x]
                up_left = prev[x - 4] if x >= 4 else 0

                p = left + up - up_left
                pa = abs(p - left)
                pb = abs(p - up)
                pc = abs(p - up_left)

                pr = left if pa <= pb and pa <= pc else (up if pb <= pc else up_left)

                out[x] = (row[x] + pr) & 0xFF

        else:
            raise ImageProcessNotImplementedError(f"Unsupported filter {filter_type}")

        return out

    # =========================================================
    # PALETTE
    # =========================================================
    @staticmethod
    def _get_palette(palette_map: dict[int, int]) -> Palette:
        return Palette(
            colors=[
                PngType_RGBA._get_color(k)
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