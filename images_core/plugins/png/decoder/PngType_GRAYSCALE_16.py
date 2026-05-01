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
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.GRAYSCALE_16)
class PngType_Grayscale16(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_Grayscale16._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):
        width, height = PngHeaderParser.parse(
            data,
            expected_encoding=PngEncoding.GRAYSCALE_16
        )

        idat = PngType_Grayscale16._parse_chunks(data)
        raw = zlib.decompress(idat)

        pixels, palette = PngType_Grayscale16._decode_scanlines(
            raw, width, height, force
        )

        return width, height, pixels, palette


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
    def _decode_scanlines(
        raw: bytes,
        width: int,
        height: int,
        force: bool
    ) -> Tuple[List[int], Palette]:

        channels = PngChannels.GRAYSCALE.value
        bytes_per_sample = 2
        bytes_per_pixel = channels * bytes_per_sample

        expected_size = height * (1 + width * bytes_per_pixel)
        if len(raw) < expected_size:
            raise InvalidImageFormatError("Corrupted scanline data")

        mv = memoryview(raw)

        palette_map: dict[int, int] = {}
        pixel_keys: List[int] = []
        pixels: List[int] = []

        prev = bytearray(width * bytes_per_pixel)

        color_count = 0

        pm_get = palette_map.get
        pm_set = palette_map.__setitem__

        i = 0

        # =========================================================
        # 1. EXTRACTION PIXELS + BUILD KEYS
        # =========================================================
        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + width * bytes_per_pixel]
            i += width * bytes_per_pixel

            out = PngType_Grayscale16._apply_filter(
                filter_type, prev, row, width
            )

            prev = out

            for p in range(0, len(out), 2):
                gray = (out[p] << 8) | out[p + 1]
                pixel_keys.append(gray)

        # =========================================================
        # 2. BUILD PALETTE MAP
        # =========================================================
        for key in pixel_keys:

            if key not in palette_map:

                if color_count >= 256:
                    if not force:
                        raise TooManyColorsError(color_count, "GRAYSCALE16")
                    break

                palette_map[key] = color_count
                color_count += 1

        # =========================================================
        # 3. BUILD PIXELS (INDEXES)
        # =========================================================
        for key in pixel_keys:
            idx = palette_map.get(key)

            if idx is None:
                idx = 255 if force else 0

            pixels.append(idx)

        # =========================================================
        # 4. BUILD PALETTE
        # =========================================================
        palette = PngType_Grayscale16._build_palette(palette_map)

        return pixels, palette

    # =========================================================
    # FILTERS
    # =========================================================
    @staticmethod
    def _apply_filter(
        filter_type: int,
        prev: bytearray,
        row: memoryview,
        width: int
    ) -> bytearray:

        bytes_per_pixel = 2
        out = bytearray(width * bytes_per_pixel)

        if filter_type == 0:
            out[:] = row

        elif filter_type == 1:
            for x in range(len(out)):
                left = out[x - bytes_per_pixel] if x >= bytes_per_pixel else 0
                out[x] = (row[x] + left) & 0xFF

        elif filter_type == 2:
            for x in range(len(out)):
                out[x] = (row[x] + prev[x]) & 0xFF

        elif filter_type == 3:
            for x in range(len(out)):
                left = out[x - bytes_per_pixel] if x >= bytes_per_pixel else 0
                up = prev[x]
                out[x] = (row[x] + ((left + up) >> 1)) & 0xFF

        elif filter_type == 4:
            for x in range(len(out)):
                left = out[x - bytes_per_pixel] if x >= bytes_per_pixel else 0
                up = prev[x]
                up_left = prev[x - bytes_per_pixel] if x >= bytes_per_pixel else 0

                p = left + up - up_left
                pa = abs(p - left)
                pb = abs(p - up)
                pc = abs(p - up_left)

                pr = left if pa <= pb and pa <= pc else (up if pb <= pc else up_left)

                out[x] = (row[x] + pr) & 0xFF

        else:
            raise ImageProcessNotImplementedError(
                f"Unsupported filter {filter_type}"
            )

        return out

    # =========================================================
    # PALETTE
    # =========================================================
    @staticmethod
    def _build_palette(palette_map: dict[int, int]) -> Palette:
        colors: List[Color] = [None] * len(palette_map)

        for key, index in palette_map.items():
            colors[index] = PngType_Grayscale16._get_color(key)

        return Palette(colors=colors)

    @staticmethod
    def _get_color(data: int) -> Color:
        return Color(
            r=(data >> 8) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=(data >> 8) & 0xFF,
        )