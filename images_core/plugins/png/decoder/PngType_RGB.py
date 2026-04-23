from typing import List, Tuple
import struct
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage
from images_core.exception.image_exception import (
    InvalidImageFormatError,
    TooManyColorsError
)
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.RGB)
class PngType_RGB(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = True) -> PCXImage:
        width, height, pixels, palette = PngType_RGB._decode(data, force)

        return PCXImage(
            width=width,
            height=height,
            pixels=pixels,
            palette=palette
        )

    # =========================================================
    # SINGLE PARSE (PERFORMANCE CORE)
    # =========================================================

    import struct
    import zlib
    import numpy as np

    @staticmethod
    def _decode(data: bytes, force: bool):
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError("Not a PNG file")

        # =====================================================
        # IHDR FAST PARSE
        # =====================================================
        ihdr_index = data.find(b'IHDR')
        if ihdr_index == -1:
            raise InvalidImageFormatError("Invalid PNG structure")

        ihdr_data = data[ihdr_index + 4: ihdr_index + 17]
        width, height, _, color_type, _, _, _ = struct.unpack(">IIBBBBB", ihdr_data)

        if color_type != 2:
            raise InvalidImageFormatError("Not RGB PNG")

        # =====================================================
        # IDAT CONCAT
        # =====================================================
        chunks = []
        offset = 8

        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]

            if chunk_type == b"IDAT":
                chunks.append(data[offset + 8:offset + 8 + length])

            offset += 12 + length

        raw = zlib.decompress(b"".join(chunks))

        # =====================================================
        # STREAM SCANLINE (NO RGB BUFFER)
        # =====================================================
        stride = width * 3 + 1
        mv = memoryview(raw)

        palette_map = {}
        palette_keys = []
        indexed_pixels = bytearray()

        get = palette_map.get
        append_palette = palette_keys.append
        append_index = indexed_pixels.append

        color_count = 0

        # =====================================================
        # MAIN LOOP (HOT PATH)
        # =====================================================
        for y in range(height):

            base = y * stride + 1  # skip filter byte
            row = mv[base: base + width * 3]

            for i in range(0, len(row), 3):

                # pack RGB -> int (fast hash)
                c = (row[i] << 16) | (row[i + 1] << 8) | row[i + 2]

                idx = get(c)

                if idx is None:
                    if not force and color_count >= 256:
                        raise TooManyColorsError(color_count, "PNG RGB")

                    idx = color_count
                    palette_map[c] = idx
                    append_palette(c)
                    color_count += 1

                # SAFE BYTE OUTPUT
                if idx >= 256:
                    idx = 255

                append_index(idx)

        # =====================================================
        # BUILD PALETTE
        # =====================================================
        palette = [
            ((c >> 16) & 255, (c >> 8) & 255, c & 255)
            for c in palette_keys
        ]

        if len(palette) < 256:
            palette.extend([(0, 0, 0)] * (256 - len(palette)))

        return width, height, list(indexed_pixels), palette
    # =========================================================
    # INTERFACE METHODS (FAST WRAPPERS)
    # =========================================================
    @staticmethod
    def _get_width(data: bytes) -> int:
        return PngType_RGB._decode(data, False)[0]

    @staticmethod
    def _get_height(data: bytes) -> int:
        return PngType_RGB._decode(data, False)[1]

    @staticmethod
    def _get_pixels(data: bytes) -> List[int]:
        return PngType_RGB._decode(data, False)[2]

    @staticmethod
    def _get_palette(data: bytes) -> List[Tuple[int, int, int]]:
        return PngType_RGB._decode(data, False)[3]