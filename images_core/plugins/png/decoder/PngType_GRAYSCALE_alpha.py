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
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder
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

        encoding = PngEncoding.GRAYSCALE_ALPHA
        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)

        pixel_keys = PngType_GRAYSCALE_ALPHA._get_pixel_keys(height, raw, width)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)

        palette = PaletteBuilder.build(palette_map=palette_map, to_color=PngType_GRAYSCALE_ALPHA.to_color)

        return width, height, pixels, palette

    @staticmethod
    def _get_pixel_keys(height: int, raw: bytes, width: int) -> list[int]:
        return list(PngType_GRAYSCALE_ALPHA._scanlines_generator(raw, width, height))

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

            out = PngFilter.apply(filter_type,prev,row,width,channels)

            prev = out

            for p in range(0, stride, channels):
                alpha, gray = PngType_GRAYSCALE_ALPHA.read_pixel(out, p)

                # pack 16-bit : GG AA
                yield (gray << 8) | alpha

    @staticmethod
    def read_pixel(out: bytearray, p: int) -> tuple[int, int]:
        gray = out[p]
        alpha = out[p + 1]
        return gray, alpha

    @staticmethod
    def to_color(data: int) -> Color:
        gray = (data >> 8) & 0xFF
        alpha = data & 0xFF

        return Color(
            r=gray,
            g=gray,
            b=gray,
        )