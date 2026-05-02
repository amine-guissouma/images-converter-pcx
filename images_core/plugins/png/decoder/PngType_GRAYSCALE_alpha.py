from typing import List, Dict, Generator
import zlib

from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import (
    InvalidImageFormatError,
    TooManyColorsError,
)
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.GRAYSCALE_ALPHA)
class PngType_GRAYSCALE_ALPHA(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_GRAYSCALE_ALPHA._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE (single pass optimisée)
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        width, height = PngHeaderParser.parse(
            data,
            expected_encoding=PngEncoding.GRAYSCALE_ALPHA
        )

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)

        palette_map: Dict[int, int] = {}
        pixels: List[int] = []
        idx = 0

        for key in PngType_GRAYSCALE_ALPHA._scanlines_generator(raw, width, height):

            if key not in palette_map:
                if idx >= 256:
                    if not force:
                        raise TooManyColorsError(idx, "GRAYSCALE_ALPHA")
                    continue
                palette_map[key] = idx
                idx += 1

            pixels.append(palette_map[key])

        palette = PngType_GRAYSCALE_ALPHA._build_palette(palette_map)

        return width, height, pixels, palette

    # =========================================================
    # SCANLINES
    # =========================================================
    @staticmethod
    def _scanlines_generator(
        raw: bytes,
        width: int,
        height: int
    ) -> Generator[int, None, None]:

        channels = PngChannels.GRAYSCALE_ALPHA.value  # = 2
        stride = width * channels

        if len(raw) < height * (1 + stride):
            raise InvalidImageFormatError("Corrupted scanline data")

        mv = memoryview(raw)

        prev = bytearray(stride)
        i = 0

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + stride]
            i += stride

            out = PngFilter.apply(
                filter_type,
                prev,
                row,
                width,
                PngChannels.GRAYSCALE_ALPHA
            )

            prev = out

            for p in range(0, stride, 2):
                gray = out[p]
                alpha = out[p + 1]

                # pack 16-bit : GG AA
                yield (gray << 8) | alpha

    # =========================================================
    # PALETTE
    # =========================================================
    @staticmethod
    def _build_palette(palette_map: Dict[int, int]) -> Palette:

        colors: List[Color] = [None] * len(palette_map)

        for key, index in palette_map.items():
            colors[index] = PngType_GRAYSCALE_ALPHA._get_color(key)

        return Palette(colors=colors)

    # =========================================================
    # COLOR
    # =========================================================
    @staticmethod
    def _get_color(data: int) -> Color:
        gray = (data >> 8) & 0xFF
        alpha = data & 0xFF

        return Color(
            r=gray,
            g=gray,
            b=gray,
        )