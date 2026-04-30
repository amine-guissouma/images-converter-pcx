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
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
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
        width, height = PngHeaderParser.parse(data,expected_encoding=PngEncoding.RGBA)

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)

        pixels, palette = PngType_RGBA._decode_scanlines(raw, width, height, force)

        return width, height, pixels, palette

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

            out = PngFilter.apply(filter_type, prev, row, width,PngChannels.TRUECOLOR_ALPHA)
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
    # PALETTE
    # =========================================================
    @staticmethod
    def _get_palette(palette_map: dict[int, int]) -> Palette:
        return Palette(colors=PngType_RGBA._get_colors(palette_map))

    @staticmethod
    def _get_colors(palette_map: dict[int, int]) -> list[Color]:
        return [
            PngType_RGBA._get_color(k)
            for k, _ in sorted(palette_map.items(), key=lambda x: x[1])
        ]

    @staticmethod
    def _get_color(data: int) -> Color:
        return Color(
            r=(data >> 16) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=data & 0xFF,
        )