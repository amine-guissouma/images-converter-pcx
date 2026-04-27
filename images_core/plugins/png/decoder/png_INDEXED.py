import struct
import zlib
from typing import List, Tuple

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Color, Palette
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.INDEXED)
class PngType_INDEXED(BaseImageDecoder):

    # =========================
    # PUBLIC API
    # =========================
    @staticmethod
    def to_image(data: bytes,force: bool = False) -> PCXImage:
        return PCXImage(
            width=PngType_INDEXED._get_width(data),
            height=PngType_INDEXED._get_height(data),
            pixels=PngType_INDEXED._get_pixels(data),
            palette=PngType_INDEXED._get_palette(data)
        )

    # =========================
    # CORE PARSER (PRIVATE)
    # =========================
    @staticmethod
    def _parse_png(data: bytes):
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError("Not a PNG file")

        width = height = bit_depth = color_type = None
        idat_data = b""
        plte_data = None
        found_iend = False

        offset = 8

        while offset < len(data):
            if offset + 8 > len(data):
                raise InvalidImageFormatError("Corrupted PNG")

            length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]
            chunk_data = data[offset + 8:offset + 8 + length]

            if chunk_type == b"IHDR":
                width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", chunk_data)

            elif chunk_type == b"IDAT":
                idat_data += chunk_data

            elif chunk_type == b"PLTE":
                plte_data = chunk_data

            elif chunk_type == b"IEND":
                found_iend = True
                break

            offset += 12 + length

        if not found_iend:
            raise InvalidImageFormatError("Missing IEND")

        if color_type != 3:
            raise InvalidImageFormatError("Not an indexed PNG")

        if bit_depth != 8:
            raise InvalidImageFormatError("Only 8-bit indexed PNG supported")

        if plte_data is None:
            raise InvalidImageFormatError("Missing PLTE")

        raw = zlib.decompress(idat_data)

        return width, height, raw, plte_data

    # =========================
    # INTERFACE METHODS
    # =========================
    @staticmethod
    def _get_width(data: bytes) -> int:
        width, _, _, _ = PngType_INDEXED._parse_png(data)
        return width

    @staticmethod
    def _get_height(data: bytes) -> int:
        _, height, _, _ = PngType_INDEXED._parse_png(data)
        return height

    @staticmethod
    def _get_palette(data: bytes) -> Palette:
        _, _, _, plte_data = PngType_INDEXED._parse_png(data)

        if len(plte_data) % 3 != 0:
            raise InvalidImageFormatError("Invalid palette")
        return Palette(colors=PngType_INDEXED.get_colors(plte_data))

    @staticmethod
    def get_colors(plte_data: bytes) -> list[Color]:
        colors: List[Color] = []

        for i in range(0, len(plte_data), 3):
            colors.append(PngType_INDEXED._get_color(i, plte_data))
        while len(colors) < 256:
            colors.append(Color(r=0, g=0, b=0))

        return colors

    @staticmethod
    def _get_color( i: int, plte_data: bytes) -> Color:
        return Color(
            r=plte_data[i],
            g=plte_data[i + 1],
            b=plte_data[i + 2]
        )

    @staticmethod
    def _get_pixels(data: bytes) -> List[int]:
        width, height, raw, _ = PngType_INDEXED._parse_png(data)

        pixels: List[int] = []

        i = 0
        for _ in range(height):
            if i >= len(raw):
                raise InvalidImageFormatError("Corrupted pixel data")

            filter_type = raw[i]
            i += 1

            if filter_type != 0:
                raise InvalidImageFormatError(f"Unsupported PNG filter: {filter_type}")

            if i + width > len(raw):
                raise InvalidImageFormatError("Corrupted row data")

            row = raw[i:i + width]
            i += width

            pixels.extend(row)

        return pixels