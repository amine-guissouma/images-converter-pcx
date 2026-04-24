import struct
import zlib
from typing import List, Tuple

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.INDEXED_ALPHA)
class PngType_INDEXED_ALPHA(BaseImageDecoder):

    # =========================================================
    # PUBLIC
    # =========================================================
    @staticmethod
    def to_image(data: bytes,force: bool = False) -> PCXImage:
        return PCXImage(
            width=PngType_INDEXED_ALPHA._get_width(data),
            height=PngType_INDEXED_ALPHA._get_height(data),
            pixels=PngType_INDEXED_ALPHA._get_pixels(data),
            palette=PngType_INDEXED_ALPHA._get_palette(data)
        )

    # =========================================================
    # INTERNAL PARSING (shared helper)
    # =========================================================
    @staticmethod
    def _parse(data: bytes):
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError("Not a PNG file")

        ihdr_index = data.find(b'IHDR')
        if ihdr_index == -1:
            raise InvalidImageFormatError("Invalid PNG structure")

        ihdr_data = data[ihdr_index + 4: ihdr_index + 4 + 13]
        width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", ihdr_data)

        if color_type != 3:
            raise InvalidImageFormatError("Not an indexed PNG")

        idat_data = b""
        palette = None
        trns = None

        offset = 8

        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]
            chunk_data = data[offset + 8:offset + 8 + length]

            if chunk_type == b"IDAT":
                idat_data += chunk_data

            elif chunk_type == b"PLTE":
                palette = chunk_data

            elif chunk_type == b"tRNS":
                trns = chunk_data

            offset += 12 + length

        if palette is None:
            raise InvalidImageFormatError("Missing palette")

        if len(palette) % 3 != 0:
            raise InvalidImageFormatError("Invalid palette")

        raw = zlib.decompress(idat_data)

        return width, height, raw, palette, trns

    # =========================================================
    # INTERFACE METHODS
    # =========================================================
    @staticmethod
    def _get_width(data: bytes) -> int:
        width, _, _, _, _ = PngType_INDEXED_ALPHA._parse(data)
        return width

    @staticmethod
    def _get_height(data: bytes) -> int:
        _, height, _, _, _ = PngType_INDEXED_ALPHA._parse(data)
        return height

    @staticmethod
    def _get_palette(data: bytes) -> Palette:
        _, _, _, colors_list, _ = PngType_INDEXED_ALPHA._parse(data)
        return PngType_INDEXED_ALPHA.make_palette(colors_list)

    @staticmethod
    def make_palette(data: bytes) ->Palette:
        colors = [ PngType_INDEXED_ALPHA._get_color(data, i)for i in range(0, len(data), 3)]
        while len(colors) < 256:
            colors.append(Color(r=0, g=0, b=0))
        return Palette(colors=colors)

    @staticmethod
    def _get_color(data: bytes, i: int) -> Color:
        return Color(
            r = data[i],
            g = data[i + 1],
            b = data[i + 2]
        )




    @staticmethod
    def _get_pixels(data: bytes) -> List[int]:
        width, height, raw, _, trns = PngType_INDEXED_ALPHA._parse(data)

        pixels: List[int] = []
        i = 0

        for _ in range(height):
            filter_type = raw[i]
            i += 1

            if filter_type != 0:
                raise InvalidImageFormatError(f"Unsupported PNG filter: {filter_type}")

            row = raw[i:i + width]
            i += width

            for idx in row:
                alpha = 255

                if trns and idx < len(trns):
                    alpha = trns[idx]

                # alpha flatten (white background)
                if alpha == 0:
                    pixels.append(255)
                else:
                    pixels.append(idx)

        return pixels