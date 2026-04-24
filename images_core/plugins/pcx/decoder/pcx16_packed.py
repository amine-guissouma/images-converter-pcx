# DECODER (4-bit PCX → IMAGE)
# =========================================================
from typing import Any, List

from images_core.plugins.pcx.pcx_encoding_enum import PcxEncoding
from images_core.core.detection.image_format_enum import ImageFormat
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PCX, PcxEncoding.COLORS_16_PACKED)
class Pcx16Packed(BaseImageDecoder):

    @staticmethod
    def to_image(data: bytes,force: bool = False) -> PCXImage:
        """Decode PCX 4-bit packed → rebuild clean image object"""

        # --------------------------------
        # VALIDATION
        # --------------------------------
        if not data or data[0] != 0x0A:
            raise InvalidImageFormatError("Not a PCX file")

        if data[3] != 4 or data[65] != 1:
            raise InvalidImageFormatError("Expected PCX 4-bit packed")

        width = Pcx16Packed._get_width(data)
        height = Pcx16Packed._get_height(data)


        pixels = Pcx16Packed._get_pixels(data)
        palette = Pcx16Packed._get_palette(data)

        return PCXImage(width, height, pixels, palette)

    @staticmethod
    def _get_width(data: bytes):
        x0 = data[4] + (data[5] << 8)
        x1 = data[8] + (data[9] << 8)

        return x1 - x0 + 1

    @staticmethod
    def _get_height(data: bytes):

        y0 = data[6] + (data[7] << 8)
        y1 = data[10] + (data[11] << 8)

        return y1 - y0 + 1

    @staticmethod
    def _get_palette(data: bytes)-> Palette:
        return Palette(colors= [Pcx16Packed._get_color(data, i) for i in range(16)])

    @staticmethod
    def _get_color(data: bytes, i: int) -> Color:
        return Color(
            r = data[16 + i * 3],
            g = data[16 + i * 3 + 1],
            b = data[16 + i * 3 + 2]
        )

    @staticmethod
    def _get_pixels(data: bytes) -> list[Any]:

        width = Pcx16Packed._get_width(data)
        height = Pcx16Packed._get_height(data)
        bytes_per_line = Pcx16Packed._get_bytes_per_line(data)
        decoded = Pcx16Packed._rle_decode(data, height, bytes_per_line)

        if len(decoded) < height * bytes_per_line:
            raise InvalidImageFormatError("Corrupted PCX stream")
        pixels = Pcx16Packed._decode_packed_pixels(decoded, width, height, bytes_per_line)
        return pixels


    # =========================================================
    # BYTES PER LINE
    # =========================================================
    @staticmethod
    def _get_bytes_per_line(data: bytes) -> int:
        return data[66] + (data[67] << 8)

    # =========================================================
    # RLE DECODE
    # =========================================================
    @staticmethod
    def _rle_decode(data: bytes, height: int, bytes_per_line: int):
        out = []
        i = 128
        target = height * bytes_per_line

        while i < len(data) and len(out) < target:
            b = data[i]
            i += 1

            if b >= 0xC0:
                count = b & 0x3F
                if i >= len(data):
                    break
                val = data[i]
                i += 1
                out.extend([val] * count)
            else:
                out.append(b)

        return out

    # =========================================================
    # PIXELS DECODE
    # =========================================================
    @staticmethod
    def _decode_packed_pixels(decoded, width, height, bytes_per_line):
        pixels = []

        for y in range(height):
            row = decoded[y * bytes_per_line:(y + 1) * bytes_per_line]

            for b in row:
                pixels.append((b >> 4) & 0x0F)
                pixels.append(b & 0x0F)

        return pixels[:width * height]
